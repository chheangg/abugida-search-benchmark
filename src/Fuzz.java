import java.util.*; import java.nio.file.*;
public class Fuzz { public static void main(String[] a) throws Exception {
  if (a.length > 0) { String l = a[1]; try (var o = Files.newBufferedWriter(Path.of(a[2]))) { for (String s : Files.readAllLines(Path.of(a[0], l, "text.txt"))) { o.write(String.join(" ", Bench.get(s, l, l.equals("my") ? "split pairs" : "syllable pairs")) + "\t" + String.join(" ", Bench.get(Bench.fold(s, l), l, "2-letter pieces")) + "\n"); } } return; }
  var r = new Random(5); int n = 0, lost = 0, ident = 0; String[][] R = {{"km","\u1780","\u17ff"},{"th","\u0e00","\u0e7f"},{"lo","\u0e80","\u0eff"},{"my","\u1000","\u109f"}};
  for (var x : R) for (int i = 0; i < 50000; i++) { var b = new StringBuilder(); int len = r.nextInt(25); for (int j = 0; j < len; j++) { int k = r.nextInt(12); if (k == 0) b.appendCodePoint(r.nextInt(0x10ffff)); else if (k == 1) b.append("\u200b\u200c \u0301a1".charAt(r.nextInt(6))); else b.append((char) (x[1].charAt(0) + r.nextInt(x[2].charAt(0) - x[1].charAt(0) + 1))); }
    String s = b.toString(); for (String h : new String[]{"syllable pairs", "split pairs", "2-letter pieces"}) { if (h.equals("split pairs") && !x[0].equals("my")) continue; var t = Bench.get(s, x[0], h); if (t.stream().anyMatch(String::isEmpty)) throw new Error("empty piece " + s); n++; }
    String f = Bench.fold(s, x[0]); if (!Bench.fold(f, x[0]).equals(f)) ident++;
    // every letter must survive in at least one piece
    for (String h : new String[]{"syllable pairs", "2-letter pieces"}) { var all = String.join("", Bench.get(s, x[0], h)); var m = Bench.RUN.matcher(Bench.norm(s)); while (m.find()) if (m.group().codePoints().anyMatch(c -> all.indexOf(c) < 0)) lost++; } }
  System.out.println(n + " garbage texts split, no crash; text lost by splitting: " + lost + "; rules that change text again on a second pass: " + ident);
  long t0 = System.nanoTime(); Bench.get("ก".repeat(200000), "th", "syllable pairs"); Bench.get("က္".repeat(100000), "my", "split pairs"); System.out.printf("200,000 letters with no space: %.2f s%n", (System.nanoTime() - t0) / 1e9); } }
