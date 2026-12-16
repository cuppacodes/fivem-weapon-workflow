// weapdump: read Rockstar's own weapon files with CodeWalker.Core, so a custom weapon copies what vanilla does.
// usage: weapdump <outdir> meta [text...]      weapons*/weaponcomponents*/weaponarchetypes*/weaponanimations*/pedpersonality/loadouts
//                                              .meta/.ymt files (every DLC and update copy); with text: only files mentioning one of them
//        weapdump <outdir> list <ext> <text>   game files with that extension whose name contains text (path, bytes)
//        weapdump <outdir> yft|ydr|ydd <name>... drawable XML (every copy; weapons are w_xx_name.yft, mags w_xx_name_mag1.yft)
//        weapdump <outdir> ytd <name>...       texture dictionary: prints each texture (name WxH format mips) and writes XML + dds
//        weapdump <outdir> ycd <text>          clip dictionaries whose name contains text: XML plus a list of clips
//        weapdump <outdir> rel <text>          audio .rel files (dat151 / dat54 / dat10) whose PATH contains text (use a path piece to pick one), as XML
//        weapdump <outdir> awc <text>          audio containers (.awc) whose path contains text: stream names, rate, samples
//        weapdump <outdir> file <path>...      local .yft / .ydr / .ytd / .ycd / .rel / .awc as XML (gen8 only: gen9 does not load)
// GTA path from env GTA5_DIR: the legacy install, or the Enhanced one (read as gen9). Dumps are Rockstar's data: keep them out of repos.
using CodeWalker.GameFiles;
using System.Text;

var outd = args[0]; Directory.CreateDirectory(outd);
var mode = args[1]; var rest = args.Skip(2).ToList();

if (mode == "file") {
    foreach (var path in rest) {
        var data = File.ReadAllBytes(path); var n = Path.GetFileName(path).ToLower(); string xml;
        var entry = new RpfBinaryFileEntry { Name = n, FileSize = (uint)data.Length };
        if (n.EndsWith(".yft")) { var f = new YftFile(); f.Load(data); xml = YftXml.GetXml(f, ""); }
        else if (n.EndsWith(".ydr")) { var f = new YdrFile(); f.Load(data); xml = YdrXml.GetXml(f, ""); }
        else if (n.EndsWith(".ytd")) { var f = new YtdFile(); f.Load(data); xml = YtdXml.GetXml(f, Path.Combine(outd, n + "_dds")); }
        else if (n.EndsWith(".ycd")) { var f = new YcdFile(); RpfFile.LoadResourceFile(f, data, 46u); xml = YcdXml.GetXml(f); }
        else if (n.EndsWith(".awc")) { var f = new AwcFile(); f.Load(data, entry); xml = AwcXml.GetXml(f, Path.Combine(outd, n + "_streams")); }
        else { var f = new RelFile(); f.Load(data, entry); xml = RelXml.GetXml(f); }
        var o = Path.Combine(outd, n + ".xml"); File.WriteAllText(o, xml); Console.WriteLine(path + " -> " + o);
    }
    return;
}

var gta = Environment.GetEnvironmentVariable("GTA5_DIR") ?? throw new Exception("set GTA5_DIR to a GTA V install folder");
var gen9 = File.Exists(Path.Combine(gta, "GTA5_Enhanced.exe"));
GTA5Keys.LoadFromPath(gta, gen9, null);
var m = new RpfManager();
m.Init(gta, gen9, s => { }, s => Console.Error.WriteLine(s), false, true);
foreach (var s in rest) JenkIndex.Ensure(s);
foreach (var s in new[] { "weapon_normal_spec_cutout_palette", "weapon_normal_spec_detail_palette", "weapon_normal_spec_palette", "weapon_normal_spec_tnt", "weapon_emissivestrong_alpha", "weapon_emissive_tnt", "weapon_normal_spec_alpha", "weapon_normal_spec_cutout_palette_tnt", "weapon_normal_detail_palette_tnt", "weapon_normal_spec_detail_tnt" }) JenkIndex.Ensure(s);

string Safe(string p) => p.Replace('\\', '/').Replace("/", "~").Replace(":", "");
int i = 0;
foreach (var rpf in m.AllRpfs) {
    if (rpf.AllEntries == null) continue;
    foreach (var e in rpf.AllEntries) {
        var n = e.Name.ToLower();
        try {
            switch (mode) {
                case "meta": {
                    if (!(n.StartsWith("weapon") || n.StartsWith("pedpersonality") || n.StartsWith("loadouts") || n.StartsWith("combatinfo") || n.StartsWith("ammo")) || !(n.EndsWith(".ymt") || n.EndsWith(".meta"))) continue;
                    var data = m.GetFileData(e.Path);
                    string xml = n.EndsWith(".meta") && data.Length > 4 && data[0] == '<' ? Encoding.UTF8.GetString(data) : MetaXml.GetXml((RpfFileEntry)e, data, out var fn);
                    if (xml == null) continue;
                    if (rest.Count > 0 && !rest.Any(x => xml.Contains(x, StringComparison.OrdinalIgnoreCase))) continue;
                    var f = Path.Combine(outd, (++i) + "__" + Safe(e.Path) + ".xml"); File.WriteAllText(f, xml); Console.WriteLine(e.Path + " (" + xml.Length + " chars)");
                    break; }
                case "list": {
                    if (!n.EndsWith("." + rest[0].TrimStart('.')) || !n.Contains(rest[1].ToLower())) continue;
                    Console.WriteLine(e.Path + "  " + (e is RpfFileEntry fe ? fe.GetFileSize() : 0)); break; }
                case "yft": case "ydr": case "ydd": {
                    if (!n.EndsWith("." + mode) || !rest.Contains(n[..^4], StringComparer.OrdinalIgnoreCase)) continue;
                    string xml = mode == "yft" ? YftXml.GetXml(m.GetFile<YftFile>(e), "") : mode == "ydr" ? YdrXml.GetXml(m.GetFile<YdrFile>(e), "") : YddXml.GetXml(m.GetFile<YddFile>(e), "");
                    var f = Path.Combine(outd, n + "__" + (++i) + ".xml"); File.WriteAllText(f, xml); Console.WriteLine(e.Path + " -> " + f); break; }
                case "ytd": {
                    if (!n.EndsWith(".ytd") || !rest.Contains(n[..^4], StringComparer.OrdinalIgnoreCase)) continue;
                    var ytd = m.GetFile<YtdFile>(e); Console.WriteLine(e.Path);
                    foreach (var t in ytd.TextureDict?.Textures?.data_items ?? new CodeWalker.GameFiles.Texture[0]) Console.WriteLine("   " + t.Name + " " + t.Width + "x" + t.Height + " " + t.Format + " mips " + t.Levels);
                    var dir = Path.Combine(outd, n + "__" + (++i)); File.WriteAllText(dir + ".xml", YtdXml.GetXml(ytd, dir + "_dds")); break; }
                case "ycd": {
                    if (!n.EndsWith(".ycd") || !n.Contains(rest[0].ToLower())) continue;
                    var ycd = m.GetFile<YcdFile>(e); if (ycd == null) continue;
                    var f = Path.Combine(outd, n + "__" + (++i) + ".xml"); File.WriteAllText(f, YcdXml.GetXml(ycd));
                    Console.WriteLine(e.Path + " -> " + f);
                    foreach (var c in ycd.ClipMapEntries ?? new ClipMapEntry[0]) { var ca = c.Clip as ClipAnimation; Console.WriteLine("   " + c.Clip?.Name + " " + c.Clip?.Type + (ca != null ? " " + ca.StartTime + ".." + ca.EndTime + " rate " + ca.Rate : "")); }
                    break; }
                case "rel": {
                    if (!(n.EndsWith(".dat151.rel") || n.EndsWith(".dat54.rel") || n.EndsWith(".dat10.rel") || n.EndsWith(".dat151.nametable")) || !e.Path.ToLower().Replace('\\', '/').Contains(rest[0].ToLower())) continue;
                    var rel = m.GetFile<RelFile>(e); if (rel == null) continue;
                    var f = Path.Combine(outd, (++i) + "__" + Safe(e.Path) + ".xml"); File.WriteAllText(f, RelXml.GetXml(rel)); Console.WriteLine(e.Path + " -> " + f); break; }
                case "awc": {
                    if (!n.EndsWith(".awc") || !e.Path.ToLower().Contains(rest[0].ToLower())) continue;
                    var awc = m.GetFile<AwcFile>(e); if (awc == null) continue;
                    Console.WriteLine(e.Path + "  streams " + (awc.Streams?.Length ?? 0));
                    foreach (var s in awc.Streams ?? new AwcStream[0]) Console.WriteLine("   " + s.Name + " " + s.FormatChunk?.SamplesPerSecond + " Hz " + s.SampleCount + " samples");
                    break; }
                default: throw new Exception("unknown mode " + mode);
            }
        } catch (Exception ex) { Console.WriteLine(e.Path + " ERROR " + ex.Message); }
    }
}
