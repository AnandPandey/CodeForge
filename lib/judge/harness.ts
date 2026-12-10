/**
 * Builds the program that is actually sent to the judge.
 *
 * STDIN_STDOUT problems: the user's code is a complete program and is sent as-is.
 * FUNCTION problems: the user implements `class Solution` with one method; we
 * append a small driver that reads one argument per line (JSON notation),
 * calls the method, and prints the return value after RESULT_MARKER. Anything
 * the user prints before the marker is their own debug output.
 *
 * This module is pure (no server-only imports) so it can be unit-tested.
 */
import type { Language } from "@/app/generated/prisma/enums";
import type { FunctionType } from "@/constants/languages";
import { CPP_TYPES, JAVA_TYPES, type FunctionSpec } from "@/lib/templates";

export const RESULT_MARKER = "<<<CF_RESULT>>>";

export function buildProgram(mode: "FUNCTION" | "STDIN_STDOUT", spec: FunctionSpec | null, language: Language, code: string) {
  if (mode !== "FUNCTION" || !spec) return code;
  switch (language) {
    case "PYTHON":
      return code + "\n\n" + pythonDriver(spec);
    case "JAVASCRIPT":
      return code + "\n\n" + jsDriver(spec);
    case "JAVA":
      // Imports go on the same line as the user's first line so compiler line numbers still match.
      return "import java.util.*; import java.io.*; " + code + "\n\n" + javaDriver(spec);
    case "CPP":
      return "#include <bits/stdc++.h>\nusing namespace std;\n#line 1 \"solution.cpp\"\n" + code + "\n\n" + cppDriver(spec);
  }
}

/** Splits a FUNCTION-mode run's stdout into the user's own prints and the returned value. */
export function splitFunctionOutput(stdout: string): { userOutput: string; result: string | null } {
  const marker = "\n" + RESULT_MARKER + "\n";
  const idx = stdout.lastIndexOf(marker);
  if (idx < 0) return { userOutput: stdout, result: null };
  return { userOutput: stdout.slice(0, idx), result: stdout.slice(idx + marker.length) };
}

// ---------------------------------------------------------------------------
// Python
// ---------------------------------------------------------------------------
function pythonDriver(spec: FunctionSpec) {
  const types = JSON.stringify(spec.params.map((p) => p.type));
  return `# ---- CodeForge driver (do not edit) ----
import sys as _cf_sys, json as _cf_json
def _cf_fmt(v, t):
    if t == "boolean": return "true" if v else "false"
    if t == "double": return "%.5f" % v
    if t in ("int", "long"): return str(int(v))
    if t == "string": return _cf_json.dumps(v, ensure_ascii=False)
    inner = t[:-2]
    return "[" + ",".join(_cf_fmt(x, inner) for x in v) + "]"
def _cf_main():
    _lines = [l for l in _cf_sys.stdin.read().split("\\n") if l.strip() != ""]
    _types = ${types}
    _args = [_cf_json.loads(_lines[i]) for i in range(len(_types))]
    _res = Solution().${spec.name}(*_args)
    _cf_sys.stdout.write("\\n${RESULT_MARKER}\\n" + _cf_fmt(_res, ${JSON.stringify(spec.returnType)}) + "\\n")
_cf_main()
`;
}

// ---------------------------------------------------------------------------
// JavaScript
// ---------------------------------------------------------------------------
function jsDriver(spec: FunctionSpec) {
  return `// ---- CodeForge driver (do not edit) ----
;(() => {
  const __fmt = (v, t) => {
    if (t === "boolean") return v ? "true" : "false";
    if (t === "double") return Number(v).toFixed(5);
    if (t === "int" || t === "long") return String(Math.trunc(Number(v)));
    if (t === "string") return JSON.stringify(v);
    const inner = t.slice(0, -2);
    return "[" + Array.from(v).map((x) => __fmt(x, inner)).join(",") + "]";
  };
  const __lines = require("fs").readFileSync(0, "utf8").split("\\n").filter((l) => l.trim() !== "");
  const __args = __lines.slice(0, ${spec.params.length}).map((l) => JSON.parse(l));
  const __r = new Solution().${spec.name}(...__args);
  process.stdout.write("\\n${RESULT_MARKER}\\n" + __fmt(__r, ${JSON.stringify(spec.returnType)}) + "\\n");
})();
`;
}

// ---------------------------------------------------------------------------
// Java
// ---------------------------------------------------------------------------
function javaConv(t: FunctionType, expr: string): string {
  switch (t) {
    case "int":
      return `Integer.parseInt(tok(${expr}))`;
    case "long":
      return `Long.parseLong(tok(${expr}))`;
    case "double":
      return `Double.parseDouble(tok(${expr}))`;
    case "boolean":
      return `tok(${expr}).equals("true")`;
    case "string":
      return `(String)(${expr})`;
    case "int[]":
      return `toIntArr(${expr})`;
    case "long[]":
      return `toLongArr(${expr})`;
    case "double[]":
      return `toDoubleArr(${expr})`;
    case "boolean[]":
      return `toBoolArr(${expr})`;
    case "string[]":
      return `toStrArr(${expr})`;
    case "int[][]":
      return `toIntMat(${expr})`;
  }
}

function javaDriver(spec: FunctionSpec) {
  const reads = spec.params
    .map((p, i) => `        ${JAVA_TYPES[p.type]} a${i} = ${javaConv(p.type, `parse(ls.get(${i}))`)};`)
    .join("\n");
  const call = `new Solution().${spec.name}(${spec.params.map((_, i) => `a${i}`).join(", ")})`;
  return `// ---- CodeForge driver (do not edit) ----
public class Main {
    static final class CfTok { final String t; CfTok(String t) { this.t = t; } }
    static String S; static int P;
    static Object parse(String s) { S = s; P = 0; return val(); }
    static void ws() { while (P < S.length() && Character.isWhitespace(S.charAt(P))) P++; }
    static Object val() {
        ws();
        char c = S.charAt(P);
        if (c == '[') {
            P++;
            java.util.ArrayList<Object> l = new java.util.ArrayList<>();
            ws();
            if (S.charAt(P) == ']') { P++; return l; }
            while (true) { l.add(val()); ws(); char d = S.charAt(P++); if (d == ']') return l; }
        }
        if (c == '"') {
            P++;
            StringBuilder b = new StringBuilder();
            while (true) {
                char d = S.charAt(P++);
                if (d == '"') break;
                if (d == '\\\\') {
                    char e = S.charAt(P++);
                    switch (e) {
                        case 'n': b.append('\\n'); break;
                        case 't': b.append('\\t'); break;
                        case 'r': b.append('\\r'); break;
                        case 'b': b.append('\\b'); break;
                        case 'f': b.append('\\f'); break;
                        case 'u': b.append((char) Integer.parseInt(S.substring(P, P + 4), 16)); P += 4; break;
                        default: b.append(e);
                    }
                } else b.append(d);
            }
            return b.toString();
        }
        int st = P;
        while (P < S.length() && S.charAt(P) != ',' && S.charAt(P) != ']' && !Character.isWhitespace(S.charAt(P))) P++;
        return new CfTok(S.substring(st, P));
    }
    static String tok(Object o) { return ((CfTok) o).t; }
    @SuppressWarnings("unchecked") static java.util.List<Object> list(Object o) { return (java.util.List<Object>) o; }
    static int[] toIntArr(Object o) { java.util.List<Object> l = list(o); int[] a = new int[l.size()]; for (int i = 0; i < a.length; i++) a[i] = Integer.parseInt(tok(l.get(i))); return a; }
    static long[] toLongArr(Object o) { java.util.List<Object> l = list(o); long[] a = new long[l.size()]; for (int i = 0; i < a.length; i++) a[i] = Long.parseLong(tok(l.get(i))); return a; }
    static double[] toDoubleArr(Object o) { java.util.List<Object> l = list(o); double[] a = new double[l.size()]; for (int i = 0; i < a.length; i++) a[i] = Double.parseDouble(tok(l.get(i))); return a; }
    static boolean[] toBoolArr(Object o) { java.util.List<Object> l = list(o); boolean[] a = new boolean[l.size()]; for (int i = 0; i < a.length; i++) a[i] = tok(l.get(i)).equals("true"); return a; }
    static String[] toStrArr(Object o) { java.util.List<Object> l = list(o); String[] a = new String[l.size()]; for (int i = 0; i < a.length; i++) a[i] = (String) l.get(i); return a; }
    static int[][] toIntMat(Object o) { java.util.List<Object> l = list(o); int[][] a = new int[l.size()][]; for (int i = 0; i < a.length; i++) a[i] = toIntArr(l.get(i)); return a; }

    static String f(int v) { return Integer.toString(v); }
    static String f(long v) { return Long.toString(v); }
    static String f(double v) { return String.format(java.util.Locale.ROOT, "%.5f", v); }
    static String f(boolean v) { return v ? "true" : "false"; }
    static String f(String s) {
        if (s == null) return "null";
        StringBuilder o = new StringBuilder("\\"");
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '"': o.append("\\\\\\""); break;
                case '\\\\': o.append("\\\\\\\\"); break;
                case '\\n': o.append("\\\\n"); break;
                case '\\r': o.append("\\\\r"); break;
                case '\\t': o.append("\\\\t"); break;
                case '\\b': o.append("\\\\b"); break;
                case '\\f': o.append("\\\\f"); break;
                default: if (c < 0x20) o.append(String.format("\\\\u%04x", (int) c)); else o.append(c);
            }
        }
        return o.append('"').toString();
    }
    static String f(int[] a) { StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(f(a[i])); } return o.append(']').toString(); }
    static String f(long[] a) { StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(f(a[i])); } return o.append(']').toString(); }
    static String f(double[] a) { StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(f(a[i])); } return o.append(']').toString(); }
    static String f(boolean[] a) { StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(f(a[i])); } return o.append(']').toString(); }
    static String f(String[] a) { StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(f(a[i])); } return o.append(']').toString(); }
    static String f(int[][] a) { StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(f(a[i])); } return o.append(']').toString(); }

    public static void main(String[] args) throws Exception {
        java.io.BufferedReader br = new java.io.BufferedReader(new java.io.InputStreamReader(System.in, java.nio.charset.StandardCharsets.UTF_8));
        java.util.ArrayList<String> ls = new java.util.ArrayList<>();
        String line;
        while ((line = br.readLine()) != null) if (!line.trim().isEmpty()) ls.add(line);
${reads}
        ${JAVA_TYPES[spec.returnType]} r = ${call};
        System.out.print("\\n${RESULT_MARKER}\\n" + f(r) + "\\n");
        System.out.flush();
    }
}
`;
}

// ---------------------------------------------------------------------------
// C++
// ---------------------------------------------------------------------------
function cppDriver(spec: FunctionSpec) {
  const reads = spec.params
    .map((p, i) => `    ${CPP_TYPES[p.type]} a${i} = cfdrv::C<${CPP_TYPES[p.type]}>::go(cfdrv::parse(cf_lines[${i}]));`)
    .join("\n");
  const call = `cf_sol.${spec.name}(${spec.params.map((_, i) => `a${i}`).join(", ")})`;
  return `// ---- CodeForge driver (do not edit) ----
namespace cfdrv {
struct V { int k = 0; std::string s; std::vector<V> a; };
static std::string S; static size_t P = 0;
static void ws() { while (P < S.size() && isspace((unsigned char)S[P])) P++; }
static void utf8(std::string& o, unsigned cp) {
    if (cp < 0x80) o += (char)cp;
    else if (cp < 0x800) { o += (char)(0xC0 | (cp >> 6)); o += (char)(0x80 | (cp & 0x3F)); }
    else { o += (char)(0xE0 | (cp >> 12)); o += (char)(0x80 | ((cp >> 6) & 0x3F)); o += (char)(0x80 | (cp & 0x3F)); }
}
static V val() {
    ws();
    V v;
    char c = S[P];
    if (c == '[') {
        P++; v.k = 2; ws();
        if (S[P] == ']') { P++; return v; }
        while (true) { v.a.push_back(val()); ws(); char d = S[P++]; if (d == ']') return v; }
    }
    if (c == '"') {
        P++; v.k = 1;
        while (true) {
            char d = S[P++];
            if (d == '"') break;
            if (d == '\\\\') {
                char e = S[P++];
                switch (e) {
                    case 'n': v.s += '\\n'; break;
                    case 't': v.s += '\\t'; break;
                    case 'r': v.s += '\\r'; break;
                    case 'b': v.s += '\\b'; break;
                    case 'f': v.s += '\\f'; break;
                    case 'u': utf8(v.s, (unsigned)std::stoul(S.substr(P, 4), nullptr, 16)); P += 4; break;
                    default: v.s += e;
                }
            } else v.s += d;
        }
        return v;
    }
    size_t st = P;
    while (P < S.size() && S[P] != ',' && S[P] != ']' && !isspace((unsigned char)S[P])) P++;
    v.s = S.substr(st, P - st);
    return v;
}
static V parse(const std::string& s) { S = s; P = 0; return val(); }
template <class T> struct C;
template <> struct C<int> { static int go(const V& v) { return std::stoi(v.s); } };
template <> struct C<long long> { static long long go(const V& v) { return std::stoll(v.s); } };
template <> struct C<double> { static double go(const V& v) { return std::stod(v.s); } };
template <> struct C<bool> { static bool go(const V& v) { return v.s == "true"; } };
template <> struct C<std::string> { static std::string go(const V& v) { return v.s; } };
template <class T> struct C<std::vector<T>> {
    static std::vector<T> go(const V& v) { std::vector<T> r; for (const V& x : v.a) r.push_back(C<T>::go(x)); return r; }
};
inline std::string F(int v) { return std::to_string(v); }
inline std::string F(long long v) { return std::to_string(v); }
inline std::string F(double v) { char b[64]; snprintf(b, sizeof b, "%.5f", v); return b; }
inline std::string F(bool v) { return v ? "true" : "false"; }
inline std::string F(const std::string& s) {
    std::string o = "\\"";
    for (unsigned char c : s) {
        switch (c) {
            case '"': o += "\\\\\\""; break;
            case '\\\\': o += "\\\\\\\\"; break;
            case '\\n': o += "\\\\n"; break;
            case '\\r': o += "\\\\r"; break;
            case '\\t': o += "\\\\t"; break;
            case '\\b': o += "\\\\b"; break;
            case '\\f': o += "\\\\f"; break;
            default:
                if (c < 0x20) { char b[8]; snprintf(b, sizeof b, "\\\\u%04x", c); o += b; }
                else o += (char)c;
        }
    }
    return o + "\\"";
}
template <class T> std::string F(const std::vector<T>& a) {
    std::string o = "[";
    for (size_t i = 0; i < a.size(); i++) { if (i) o += ","; o += F((T)a[i]); }
    return o + "]";
}
}  // namespace cfdrv

int main() {
    std::vector<std::string> cf_lines;
    std::string cf_line;
    while (std::getline(std::cin, cf_line)) {
        if (!cf_line.empty() && cf_line.back() == '\\r') cf_line.pop_back();
        if (cf_line.find_first_not_of(" \\t") != std::string::npos) cf_lines.push_back(cf_line);
    }
${reads}
    Solution cf_sol;
    auto cf_r = ${call};
    std::cout << "\\n${RESULT_MARKER}\\n" << cfdrv::F(cf_r) << "\\n";
    std::cout.flush();
    return 0;
}
`;
}

// ---------------------------------------------------------------------------
// Input validation for FUNCTION-mode test cases (used by editors and imports)
// ---------------------------------------------------------------------------
function matches(value: unknown, t: FunctionType): boolean {
  switch (t) {
    case "int":
      return Number.isInteger(value) && Math.abs(value as number) <= 2147483647;
    case "long":
      return Number.isInteger(value);
    case "double":
      return typeof value === "number";
    case "boolean":
      return typeof value === "boolean";
    case "string":
      return typeof value === "string";
    default: {
      if (!Array.isArray(value)) return false;
      const inner = t.slice(0, -2) as FunctionType;
      return value.every((v) => matches(v, inner));
    }
  }
}

/** Returns an error message if `input` is not one valid JSON argument per line for `spec`. */
export function validateFunctionInput(spec: FunctionSpec, input: string): string | null {
  const lines = input.split("\n").filter((l) => l.trim() !== "");
  if (lines.length !== spec.params.length) {
    return `Expected ${spec.params.length} non-empty line(s) (one per parameter), found ${lines.length}`;
  }
  for (let i = 0; i < lines.length; i++) {
    const p = spec.params[i];
    let value: unknown;
    try {
      value = JSON.parse(lines[i]);
    } catch {
      return `Line ${i + 1} (${p.name}) is not valid JSON`;
    }
    if (!matches(value, p.type)) return `Line ${i + 1} (${p.name}) is not a valid ${p.type}`;
  }
  return null;
}
