/**
 * Judge integration: compiles and runs real solutions in all four languages
 * through the generated FUNCTION-mode drivers. Requires `docker compose up judge`.
 */
import { beforeAll, describe, expect, it } from "vitest";
import { judgeUp, runCurated } from "./judge-helpers";

beforeAll(async () => {
  if (!(await judgeUp())) throw new Error("Judge is not running (docker compose up -d judge)");
});

const SOLUTIONS: Record<string, Partial<Record<"JAVA" | "CPP" | "JAVASCRIPT", string>>> = {
  "pair-sum-indices": {
    JAVA: `class Solution {
    public int[] pairSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            Integer j = seen.get(target - nums[i]);
            if (j != null) return new int[]{j, i};
            seen.put(nums[i], i);
        }
        return new int[0];
    }
}`,
    CPP: `class Solution {
public:
    vector<int> pairSum(vector<int>& nums, int target) {
        unordered_map<int, int> seen;
        for (int i = 0; i < (int)nums.size(); i++) {
            auto it = seen.find(target - nums[i]);
            if (it != seen.end()) return {it->second, i};
            seen[nums[i]] = i;
        }
        return {};
    }
};`,
    JAVASCRIPT: `class Solution {
    pairSum(nums, target) {
        const seen = new Map();
        for (let i = 0; i < nums.length; i++) {
            if (seen.has(target - nums[i])) return [seen.get(target - nums[i]), i];
            seen.set(nums[i], i);
        }
        return [];
    }
}`,
  },
  "postfix-evaluator": {
    JAVA: `class Solution {
    public int evalPostfix(String[] tokens) {
        Deque<Integer> st = new ArrayDeque<>();
        for (String t : tokens) {
            switch (t) {
                case "+": { int b = st.pop(), a = st.pop(); st.push(a + b); break; }
                case "-": { int b = st.pop(), a = st.pop(); st.push(a - b); break; }
                case "*": { int b = st.pop(), a = st.pop(); st.push(a * b); break; }
                case "/": { int b = st.pop(), a = st.pop(); st.push(a / b); break; }
                default: st.push(Integer.parseInt(t));
            }
        }
        return st.peek();
    }
}`,
    CPP: `class Solution {
public:
    int evalPostfix(vector<string>& tokens) {
        vector<long long> st;
        for (auto& t : tokens) {
            if (t == "+" || t == "-" || t == "*" || t == "/") {
                long long b = st.back(); st.pop_back();
                long long a = st.back(); st.pop_back();
                st.push_back(t == "+" ? a + b : t == "-" ? a - b : t == "*" ? a * b : a / b);
            } else st.push_back(stoll(t));
        }
        return (int)st.back();
    }
};`,
    JAVASCRIPT: `class Solution {
    evalPostfix(tokens) {
        const st = [];
        for (const t of tokens) {
            if ("+-*/".includes(t) && t.length === 1) {
                const b = st.pop(), a = st.pop();
                st.push(t === "+" ? a + b : t === "-" ? a - b : t === "*" ? a * b : Math.trunc(a / b));
            } else st.push(Number(t));
        }
        return st[st.length - 1];
    }
}`,
  },
  "smallest-covering-window": {
    JAVA: `class Solution {
    public String minWindow(String s, String t) {
        int[] need = new int[128];
        for (char c : t.toCharArray()) need[c]++;
        int missing = t.length(), left = 0, bestLen = Integer.MAX_VALUE, bestStart = 0;
        for (int r = 0; r < s.length(); r++) {
            if (need[s.charAt(r)]-- > 0) missing--;
            if (missing == 0) {
                while (need[s.charAt(left)] < 0) need[s.charAt(left++)]++;
                if (r - left + 1 < bestLen) { bestLen = r - left + 1; bestStart = left; }
                need[s.charAt(left++)]++;
                missing++;
            }
        }
        return bestLen == Integer.MAX_VALUE ? "" : s.substring(bestStart, bestStart + bestLen);
    }
}`,
  },
  "merge-overlapping-ranges": {
    JAVA: `class Solution {
    public int[][] mergeRanges(int[][] ranges) {
        Arrays.sort(ranges, (a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]));
        List<int[]> out = new ArrayList<>();
        for (int[] r : ranges) {
            if (!out.isEmpty() && r[0] <= out.get(out.size() - 1)[1])
                out.get(out.size() - 1)[1] = Math.max(out.get(out.size() - 1)[1], r[1]);
            else out.add(new int[]{r[0], r[1]});
        }
        return out.toArray(new int[0][]);
    }
}`,
    CPP: `class Solution {
public:
    vector<vector<int>> mergeRanges(vector<vector<int>>& r) {
        sort(r.begin(), r.end());
        vector<vector<int>> out;
        for (auto& x : r) {
            if (!out.empty() && x[0] <= out.back()[1]) out.back()[1] = max(out.back()[1], x[1]);
            else out.push_back(x);
        }
        return out;
    }
};`,
  },
  "course-plan-feasible": {
    CPP: `class Solution {
public:
    bool canFinish(int n, vector<vector<int>>& pre) {
        vector<vector<int>> g(n); vector<int> indeg(n);
        for (auto& p : pre) { g[p[1]].push_back(p[0]); indeg[p[0]]++; }
        queue<int> q; for (int i = 0; i < n; i++) if (!indeg[i]) q.push(i);
        int done = 0;
        while (!q.empty()) { int u = q.front(); q.pop(); done++; for (int v : g[u]) if (--indeg[v] == 0) q.push(v); }
        return done == n;
    }
};`,
  },
  "stair-climbing-ways": {
    JAVA: `class Solution {
    public long climbWays(int n) {
        long a = 1, b = 1;
        for (int i = 1; i < n; i++) { long c = a + b; a = b; b = c; }
        return b;
    }
}`,
    JAVASCRIPT: `class Solution {
    climbWays(n) { let a = 1, b = 1; for (let i = 1; i < n; i++) [a, b] = [b, a + b]; return b; }
}`,
  },
};

describe("FUNCTION-mode drivers (real judge)", () => {
  for (const [slug, byLang] of Object.entries(SOLUTIONS)) {
    for (const [lang, code] of Object.entries(byLang)) {
      it(`${lang} solves ${slug}`, async () => {
        const r = await runCurated(slug, lang as "JAVA", code!);
        expect(r.compileError).toBeNull();
        expect(r.passed.every(Boolean)).toBe(true);
      });
    }
  }

  it("a wrong Java answer fails some tests", async () => {
    const r = await runCurated(
      "stair-climbing-ways",
      "JAVA",
      "class Solution { public long climbWays(int n) { return n; } }",
    );
    expect(r.compileError).toBeNull();
    expect(r.passed.some((p) => !p)).toBe(true);
  });

  it("a Java compile error is reported", async () => {
    const r = await runCurated("stair-climbing-ways", "JAVA", "class Solution { public long climbWays(int n) { return n } }");
    expect(r.compileError).toMatch(/error/);
  });

  it("C++ compiler errors point at the user's own line numbers", async () => {
    const r = await runCurated("stair-climbing-ways", "CPP", "class Solution {\npublic:\n  long long climbWays(int n) { return n }\n};");
    expect(r.compileError).toMatch(/solution\.cpp:3/);
  });
});
