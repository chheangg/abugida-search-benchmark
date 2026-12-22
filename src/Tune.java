import java.nio.file.*; import java.util.*; import java.util.regex.*;
import org.apache.lucene.analysis.core.*; import org.apache.lucene.document.*; import org.apache.lucene.index.*; import org.apache.lucene.search.*; import org.apache.lucene.store.*;
/** Tune root lang dev|test flags,flags,... shares: tries general rules on top of the letter backup. dev = even search numbers, test = odd ones.
 *  R repeated letters count once, C r/l inside a cluster is optional, V short and long a are one, S letters one apart, E first and last letter, N plain letters: no sound rules and no syllable pairs. "-" = none.
 *  Tune root lang pieces flags: writes the letter pieces of every text to ours.txt, for engines that are given ready-cut text. */
public class Tune {
  static final Pattern THC = Pattern.compile("([กขซดตทบปผฝพฟหอ])ร(?=[\u0e01-\u0e3a\u0e45])"), LOC = Pattern.compile("([\u0e81-\u0eae&&[^ລ]])ລ(?=[\u0eb0-\u0ebd\u0e81-\u0eae])");
  static String fold(String s, String l, String f) { s = f.contains("N") ? Bench.norm(s) : Bench.fold(s, l);
    if (f.contains("R")) s = s.replaceAll("([\\p{L}\\p{M}])\\1+", "$1");
    if (f.contains("C")) s = switch (l) { case "th" -> THC.matcher(s).replaceAll("$1"); case "lo" -> LOC.matcher(s).replaceAll("$1"); case "km" -> s.replace("\u17d2\u179a", "").replace("\u17d2\u179b", ""); case "my", "shn", "mnw", "blk" -> s.replaceAll("[\u103b\u103c]", ""); default -> s; };
    if (f.contains("V")) s = switch (l) { case "th" -> s.replace("\u0e33", "\u0e32\u0e21").replaceAll("[\u0e30\u0e31]", "\u0e32"); case "lo" -> s.replace("\u0eb3", "\u0eb2\u0ea1").replaceAll("[\u0eb0\u0eb1]", "\u0eb2"); case "km" -> s.replaceAll("[\u17c7\u17c8]", ""); default -> s; };
    return s; }
  static List<String> letters(String s, String l, String f) { var o = new ArrayList<String>(); var m = Bench.RUN.matcher(Bench.norm(fold(s, l, f)));
    while (m.find()) { var u = m.group().codePoints().mapToObj(Character::toString).toList(); char a = m.group().charAt(0); if (a < 0xe00 || a >= 0x1800) { o.add(m.group()); continue; } int n = u.size();
      if (n == 1) o.add(m.group()); for (int i = 0; i + 2 <= n; i++) o.add(u.get(i) + u.get(i + 1)); if (f.contains("S")) for (int i = 0; i + 3 <= n; i++) o.add(u.get(i) + "0" + u.get(i + 2)); if (f.contains("E")) { o.add("1" + u.get(0)); o.add(u.get(n - 1) + "2"); } }
    return o; }
  public static void main(String[] a) throws Exception { String l = a[1]; Path w = Path.of(a[0], l); if (a[2].equals("pieces")) { try (var o = Files.newBufferedWriter(w.resolve("ours.txt"))) { for (String x : Files.readAllLines(w.resolve("text.txt"))) o.write("x\t" + String.join(" ", letters(x, l, a[3])) + "\n"); } return; }
    int half = a[2].equals("dev") ? 0 : a[2].equals("test") ? 1 : -1;
    var docs = Files.readAllLines(w.resolve("docs.tsv")).stream().map(x -> x.split("\t", 2)).toList(); var rel = new HashMap<String,Set<String>>(); for (String x : Files.readAllLines(w.resolve("qrels.tsv"))) { var p = x.split("\t"); rel.put(p[0], Set.of(p[1].split(" "))); }
    var ft = new HashMap<String,String>(); var nt = new HashMap<String,String>(); for (var d : docs) { ft.put(d[0], Bench.fold(d[1], l).replace(" ", "")); nt.put(d[0], Bench.norm(d[1]).replace(" ", "")); }
    var qs = new ArrayList<String[]>(); for (String x : Files.readAllLines(w.resolve("queries.tsv"))) { var p = x.split("\t", 2); String k = p[0].split("-")[0]; if (half >= 0 && Integer.parseInt(p[0].replaceAll(".*\\D", "")) % 2 != half) continue; if (k.equals("alias")) { String t = nt.get(rel.get(p[0]).iterator().next()), q = Bench.norm(p[1]).replace(" ", ""); int d = Bench.lev(q, t); k = d == 0 ? "spacing" : t.length() >= 5 && d <= 2 ? "misspelt" : "othername"; } qs.add(new String[]{p[0], p[1], k}); }
    String pairs = l.equals("km") || l.equals("th") || l.equals("lo") ? "syllable pairs" : "split pairs";
    for (String f : a[3].split(",")) { var dir = new ByteBuffersDirectory();
      try (var iw = new IndexWriter(dir, new IndexWriterConfig(new WhitespaceAnalyzer()))) { for (var d : docs) { var x = new Document(); x.add(new StoredField("id", d[0])); if (!f.contains("N")) x.add(new TextField("t", String.join(" ", Bench.tok(d[1], l, pairs)), Field.Store.NO)); x.add(new TextField("f", String.join(" ", letters(d[1], l, f)), Field.Store.NO)); iw.addDocument(x); } }
      try (var r = DirectoryReader.open(dir)) { var s = new IndexSearcher(r); var sf = s.storedFields();
        for (String share : a[4].split(",")) { double mm = Double.parseDouble(share); var z = new TreeMap<String,double[]>();
          for (var q : qs) { var b = new BooleanQuery.Builder(); int n = 0; for (String t : Bench.tok(q[1], l, pairs)) b.add(new TermQuery(new Term("t", t)), BooleanClause.Occur.SHOULD); var in = new BooleanQuery.Builder(); for (String t : new LinkedHashSet<>(letters(q[1], l, f))) { in.add(new TermQuery(new Term("f", t)), BooleanClause.Occur.SHOULD); n++; }
            Query c = b.add(in.build(), BooleanClause.Occur.SHOULD).build(); if (mm > 0 && n > 0) { in.setMinimumNumberShouldMatch(Math.max(1, (int) Math.floor(mm * n))); c = new BooleanQuery.Builder().add(c, BooleanClause.Occur.SHOULD).add(in.build(), BooleanClause.Occur.FILTER).build(); }
            var h = s.search(c, 10).scoreDocs; var g = rel.get(q[0]); var v = z.computeIfAbsent(q[2], e -> new double[5]); v[0]++; int hit = 0; String fq = Bench.fold(q[1], l).replace(" ", ""), fw = ft.get(g.iterator().next()); boolean one = false;
            for (int j = 0; j < h.length; j++) { String id = sf.document(h[j].doc).get("id"); if (g.contains(id)) { hit++; if (j == 0) { v[2]++; one = true; } } else if (!ft.get(id).contains(fq) && !ft.get(id).contains(fw)) v[3]++; } double got = (double) hit / Math.min(10, g.size()); v[1] += got; v[4] += h.length;
            System.err.println("Q\t" + f + " " + share + "\t1.0\t" + q[2] + "\t" + q[0] + "\t" + got + "\t" + (one ? 1 : 0)); }
          System.out.printf("%s-%s | %-6s share %.2f", w.getParent().getFileName(), l, f, mm); for (var e : z.entrySet()) { var v = e.getValue(); System.out.printf(" | %s(%.0f) %.1f/%.1f junk %.1f of %.1f", e.getKey(), v[0], 100*v[1]/v[0], 100*v[2]/v[0], v[3]/v[0], v[4]/v[0]); } System.out.println(); } } } } }
