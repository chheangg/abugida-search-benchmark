import java.nio.file.*; import java.util.*; import java.util.regex.*; import java.io.*;
import org.apache.lucene.analysis.*; import org.apache.lucene.analysis.core.*; import org.apache.lucene.analysis.icu.*; import org.apache.lucene.analysis.icu.segmentation.*; import org.apache.lucene.analysis.standard.*; import org.apache.lucene.analysis.tokenattributes.*;
import org.apache.lucene.document.*; import org.apache.lucene.index.*; import org.apache.lucene.search.*; import org.apache.lucene.store.*;
public class Bench {
  static final Map<String,Pattern> C = Map.of(
    "km", Pattern.compile("[\u1780-\u17b3](?:\u17d2[\u1780-\u17b3]|[\u17b4-\u17d1\u17d3\u17dd]){0,30}|[\u1780-\u17ff]"),
    "th", Pattern.compile("[\u0e40-\u0e44]?[\u0e01-\u0e2e][\u0e31\u0e34-\u0e3a\u0e47-\u0e4e]*[\u0e30\u0e32\u0e33\u0e45]*|[\u0e00-\u0e7f]"),
    "lo", Pattern.compile("[\u0ec0-\u0ec4]?[\u0e81-\u0eae\u0edc-\u0edf][\u0eb1\u0eb4-\u0ebc\u0ec8-\u0ece]*[\u0eb0\u0eb2\u0eb3\u0ebd]*|[\u0e80-\u0eff]"),
    "my", Pattern.compile("[\u1000-\u102a\u103f\u1050-\u1055](?:\u1039[\u1000-\u1021]|\u103a\u1039[\u1000-\u1021]|[\u102b-\u1038\u103a-\u103e\u1056-\u1059]|[\u1000-\u1021](?=\u103a|[\u1037]\u103a)){0,30}|[\u1000-\u109f]"));
  static final Pattern RUN = Pattern.compile("[\u0f40-\u0fbc]+|[\u1780-\u17d3\u17dd]+|[\u0e00-\u0e4e]+|[\u0e80-\u0ece\u0edc-\u0edf]+|[\u1000-\u103f\u1050-\u109f\uaa60-\uaa7f]+|[\\p{L}\\p{M}\\p{N}]+");
  static final Pattern MY_SPLIT = Pattern.compile("[\\p{L}&&[\u1000-\u109f\uaa60-\uaa7f]][\\p{M}&&[\u1000-\u109f\uaa60-\uaa7f]]*|[\u1000-\u109f\uaa60-\uaa7f]"), BO = Pattern.compile("[\u0f40-\u0f6c][\u0f71-\u0fbc]*|[\u0f40-\u0fbc]"), MM = Pattern.compile("[\u1000-\u109f\uaa60-\uaa7f]");
  /** -Dany=true: cut letters in every script and use no language rules at all */
  static final boolean ANY = Boolean.getBoolean("any");
  static Pattern cluster(String l) { return l.equals("bo") || l.equals("dz") ? BO : l.equals("shn") || l.equals("mnw") || l.equals("blk") ? MM : C.get(l); }
  static String norm(String s) { return com.ibm.icu.text.Normalizer2.getNFCInstance().normalize(s).replaceAll("[\u200b-\u200d\u2060]","").replace("\u0e4d\u0e32","\u0e33").replace("\u0ecd\u0eb2","\u0eb3").replace("\u0edc","\u0eab\u0e99").replace("\u0edd","\u0eab\u0ea1").toLowerCase(Locale.ROOT); }
  static List<String> clusters(String r, String l) { var o = new ArrayList<String>(); var m = cluster(l).matcher(r); while (m.find()) o.add(m.group()); return o; }
  static List<String> tok(String s, String l, String how) throws IOException {
    var o = new ArrayList<String>();
    if (how.startsWith("ICU") || how.startsWith("Lucene")) {
      Tokenizer t = how.startsWith("ICU") ? new ICUTokenizer() : new StandardTokenizer(); t.setReader(new StringReader(s)); var f = new ICUNormalizer2Filter(t); var a = f.addAttribute(CharTermAttribute.class); f.reset(); while (f.incrementToken()) o.add(a.toString()); f.close(); return o; }
    var m = RUN.matcher(norm(s));
    while (m.find()) { String r = m.group(); boolean own = ANY && how.contains("letter") || r.charAt(0) >= 0xe00 && r.charAt(0) < 0x1800 && String.join("", clusters(r, l)).equals(r);
      if (!own) { o.add(r); continue; }
      List<String> u = how.contains("letter") ? r.codePoints().mapToObj(Character::toString).toList() : how.contains("split") ? MY_SPLIT.matcher(r.replace("\u1039", "")).results().map(MatchResult::group).toList() : clusters(r, l);
      int n = how.contains("3") ? 3 : 2; if (u.size() < n) o.add(r); for (int i = 0; i + n <= u.size(); i++) o.add(String.join("", u.subList(i, i + n))); }
    return o; }

  static String tr(String s, String... g) { for (String x : g) { String t = x.substring(0, 1); for (int i = 1; i < x.length(); i++) s = s.replace(x.substring(i, i + 1), t); } return s; }
  static String fold(String s, String l) { s = norm(s); if (ANY) return s;
    if (l.equals("km")) return tr(s.replaceAll("[\u17c9-\u17d1]", "").replace("\u17d2\u1784", "\u17d2\u1789"), "កគ", "ខឃ", "ចជ", "ឆឈ", "ដឌតទ", "ថឋឍធ", "ណន", "បព", "ផភ", "លឡ", "\u17b7\u17b8\u17b9\u17ba", "\u17bb\u17bc");
    if (l.equals("th")) return tr(s.replaceAll("[\u0e01-\u0e2e][\u0e34\u0e38]?\u0e4c", "").replaceAll("[\u0e47-\u0e4e]", ""), "กขฃคฅฆ", "ชฉฌ", "ซศษส", "ยญ", "ดฎ", "ตฏ", "นณ", "ทฐฑฒถธ", "พผภ", "ฟฝ", "รลฬ", "หฮ", "\u0e34\u0e35", "\u0e36\u0e37", "\u0e38\u0e39", "ไใ");
    if (l.equals("lo")) return tr(s.replaceAll("[\u0e81-\u0eae]\u0ecc", "").replaceAll("[\u0ec8-\u0ecc]", ""), "ລຣ\u0ebc", "ຄຂ", "ຊສ", "ທຖ", "ພຜ", "ຟຝ", "ຫຮ", "ຍຢ", "\u0eb4\u0eb5\u0eb6\u0eb7", "\u0eb8\u0eb9", "ໄໃ");
    if (l.equals("bo") || l.equals("dz")) return tr(s.replaceAll("[\u0f71\u0fb7]", ""), "\u0f4a\u0f4f", "\u0f4b\u0f50", "\u0f4c\u0f51", "\u0f4e\u0f53", "\u0f65\u0f64");
    return tr(s.replace("\u1075\u103b", "\u1078").replaceAll("[\u1014\u1019]\u103a", "\u1036").replaceAll("[\u1037\u1038\u1087-\u108d\u108f\uaa7b]", ""), "ဂဃ", "ဇဈ", "ဒဓဍဎ", "ဗဘ", "တဋ", "ထဌ", "နဏ", "လဠ", "\u102d\u102e", "\u102f\u1030", "\u102c\u102b", "\u103b\u103c", "\u1005\u1006", "\u101a\u101b", "\u1004\u105a", "\u1009\u1025", "\u101d\u1040"); }
  /** Elasticsearch's "fuzziness": "AUTO": words of 1-2 letters exact, 3-5 one change, longer two */
  static Query fuzzy(Term t) { int n = t.text().codePointCount(0, t.text().length()); return n < 3 ? new TermQuery(t) : new FuzzyQuery(t, n < 6 ? 1 : 2); }
  static int lev(String a, String b) { int[] p = new int[b.length()+1]; for (int j = 0; j < p.length; j++) p[j] = j; for (int i = 1; i <= a.length(); i++) { int d = p[0]; p[0] = i; for (int j = 1; j < p.length; j++) { int t = p[j]; p[j] = Math.min(Math.min(p[j], p[j-1]) + 1, d + (a.charAt(i-1) == b.charAt(j-1) ? 0 : 1)); d = t; } } return p[b.length()]; }
  /** what the lighter second field holds: the same pieces, or letter pieces for "pairs + N-letter backup" */
  static String back(String how) { return how.contains("+ 2") ? "2-letter pieces" : how.contains("+ 3") ? "3-letter pieces" : how; }
  static final Map<String,List<String>> SEG = new HashMap<>(); // text -> pieces from another tool
  static List<String> get(String s, String l, String how) throws IOException { if (how.contains(" + ")) how = how.substring(0, how.indexOf(" + ")); if (how.startsWith("seg:")) return SEG.getOrDefault(s, List.of()); if (!how.equals("Elasticsearch thai")) return tok(s, l, how); var o = new ArrayList<String>(); try (var an = new org.apache.lucene.analysis.th.ThaiAnalyzer(CharArraySet.EMPTY_SET); var f = an.tokenStream("t", s)) { var c = f.addAttribute(CharTermAttribute.class); f.reset(); while (f.incrementToken()) o.add(c.toString()); f.end(); } return o; }
  public static void main(String[] a) throws Exception {
    String l = a[1]; Path w = Path.of(a[0], l); var docs = Files.readAllLines(w.resolve("docs.tsv")).stream().map(x -> x.split("\t", 2)).toList(); var rel = new HashMap<String,Set<String>>(); for (String x : Files.readAllLines(w.resolve("qrels.tsv"))) { var p = x.split("\t"); rel.put(p[0], Set.of(p[1].split(" "))); }
    var ft = new HashMap<String,String>(); for (var d : docs) ft.put(d[0], fold(d[1], l).replace(" ", ""));
    var nt = new HashMap<String,String>(); for (var d : docs) nt.put(d[0], norm(d[1]).replace(" ", ""));
    var qs = new ArrayList<String[]>(); for (String x : Files.readAllLines(w.resolve("queries.tsv"))) { var p = x.split("\t", 2); String k = p[0].split("-")[0]; if (k.equals("alias")) { String t = nt.get(rel.get(p[0]).iterator().next()), q = norm(p[1]).replace(" ", ""); int d = lev(q, t); if (d == 0) k = "spacing"; else if (t.length() >= 5 && d <= 2) k = "misspelt" + (Integer.parseInt(p[0].split("-")[1]) % 2 == 0 ? "A" : "B"); else k = "othername"; } qs.add(new String[]{p[0], p[1], k}); }
if (a.length > 3) { var ks = new ArrayList<>(rel.keySet()); Collections.sort(ks); var vs = new ArrayList<Set<String>>(); for (var k : ks) vs.add(rel.get(k)); Collections.shuffle(vs, new Random(3)); for (int i = 0; i < ks.size(); i++) rel.put(ks.get(i), vs.get(i)); }
    var hows = List.of(a[2].split(","));
    var texts = Files.readAllLines(w.resolve("text.txt"));
    for (String how : hows) { SEG.clear(); if (how.startsWith("seg:")) { var lines = Files.readAllLines(w.resolve(how.substring(4).replaceAll(" \\+.*", "") + ".seg")); if (lines.size() != texts.size()) throw new IllegalStateException(how + " has " + lines.size() + " lines"); for (int i = 0; i < lines.size(); i++) { var o = new ArrayList<String>(); for (String x : lines.get(i).split("\t")) { String y = norm(x).replaceAll("[^\\p{L}\\p{M}\\p{N}]", ""); if (!y.isEmpty()) o.add(y); } SEG.put(texts.get(i), o); } }
      var dir = new ByteBuffersDirectory();
      try (var iw = new IndexWriter(dir, new IndexWriterConfig(new WhitespaceAnalyzer()))) { for (var d : docs) { var x = new Document(); x.add(new StoredField("id", d[0])); x.add(new TextField("t", String.join(" ", get(d[1], l, how)), Field.Store.NO)); x.add(new TextField("f", String.join(" ", get(how.contains("plain") ? d[1] : fold(d[1], l), l, back(how))), Field.Store.NO)); iw.addDocument(x); } }
      try (var r = DirectoryReader.open(dir)) { var s = new IndexSearcher(r);
        for (float wt : ((how.startsWith("seg:") && !how.contains(" + ")) || how.endsWith("letter pieces") ? new float[]{0} : how.contains(" + ") ? new float[]{1f} : how.contains("fuzzy") ? new float[]{0} : new float[]{0, .5f})) { var z = new TreeMap<String,double[]>();
          for (var q : qs) { var b = new BooleanQuery.Builder(); for (String t : get(q[1], l, how)) b.add(how.contains("fuzzy") ? fuzzy(new Term("t", t)) : new TermQuery(new Term("t", t)), BooleanClause.Occur.SHOULD); if (wt > 0) for (String t : get(how.contains("plain") ? q[1] : fold(q[1], l), l, back(how))) b.add(new BoostQuery(new TermQuery(new Term("f", t)), wt), BooleanClause.Occur.SHOULD);
            var h = s.search(b.build(), 10).scoreDocs; var g = rel.get(q[0]); var v = z.computeIfAbsent(q[2], e -> new double[4]); v[0]++; int f = 0; double rr = 0; String fq = fold(q[1], l).replace(" ", ""), fw = ft.get(g.iterator().next());
            for (int j = 0; j < h.length; j++) { String id = s.storedFields().document(h[j].doc).get("id"); if (g.contains(id)) { if (f++ == 0) rr = 1. / (j + 1); if (j == 0) v[2]++; } else if (!ft.get(id).contains(fq) && !ft.get(id).contains(fw)) v[3]++; } v[1] += (double) f / Math.min(10, g.size()); System.err.println("Q\t" + how + "\t" + wt + "\t" + q[2] + "\t" + q[0] + "\t" + (double) f / Math.min(10, g.size()) + "\t" + (h.length > 0 && g.contains(s.storedFields().document(h[0].doc).get("id")) ? 1 : 0) + "\t" + rr); }
          System.out.printf("%s | %-18s | sounds-like %.1f", l, how, wt); for (var e : z.entrySet()) { var v = e.getValue(); System.out.printf(" | %s(%.0f) %.1f/%.1f junk %.1f", e.getKey(), v[0], 100*v[1]/v[0], 100*v[2]/v[0], v[3]/v[0]); } System.out.println(); } } }
  }
}
