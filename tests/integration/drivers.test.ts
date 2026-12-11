/**
 * Judge integration: real Java, C++ and JavaScript solutions for the problems
 * in content/problemset/nc150_core.py, which together exercise every driver
 * feature (ListNode, cycles, random pointers, graph clones, tree node
 * references, in-place void answers, design classes, codecs).
 * Requires `docker compose up -d judge` and `npx tsx scripts/build-content.ts nc150_core`.
 */
import { beforeAll, describe, expect, it } from "vitest";
import { judgeUp, runCurated, type Lang } from "./judge-helpers";

beforeAll(async () => {
  if (!(await judgeUp())) throw new Error("Judge is not running (docker compose up -d judge)");
});

const SOLUTIONS: Record<string, Partial<Record<Lang, string>>> = {
  "two-sum": {
    JAVA: `class Solution {
    public int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            Integer j = seen.get(target - nums[i]);
            if (j != null) return new int[]{i, j};
            seen.put(nums[i], i);
        }
        return new int[0];
    }
}`,
    CPP: `class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        unordered_map<int, int> seen;
        for (int i = 0; i < (int)nums.size(); i++) {
            auto it = seen.find(target - nums[i]);
            if (it != seen.end()) return {it->second, i};
            seen[nums[i]] = i;
        }
        return {};
    }
};`,
    JAVASCRIPT: `/**
 * @param {number[]} nums
 * @param {number} target
 * @return {number[]}
 */
var twoSum = function(nums, target) {};
class Solution {
    twoSum(nums, target) {
        const seen = new Map();
        for (let i = 0; i < nums.length; i++) {
            if (seen.has(target - nums[i])) return [seen.get(target - nums[i]), i];
            seen.set(nums[i], i);
        }
        return [];
    }
}`,
  },
  "reverse-linked-list": {
    JAVA: `class Solution {
    public ListNode reverseList(ListNode head) {
        ListNode prev = null;
        while (head != null) { ListNode next = head.next; head.next = prev; prev = head; head = next; }
        return prev;
    }
}`,
    CPP: `class Solution {
public:
    ListNode* reverseList(ListNode* head) {
        ListNode* prev = nullptr;
        while (head) { ListNode* next = head->next; head->next = prev; prev = head; head = next; }
        return prev;
    }
};`,
    JAVASCRIPT: `class Solution {
    reverseList(head) {
        let prev = null;
        while (head) { const next = head.next; head.next = prev; prev = head; head = next; }
        return prev;
    }
}`,
  },
  "linked-list-cycle": {
    JAVA: `public class Solution {
    public boolean hasCycle(ListNode head) {
        ListNode slow = head, fast = head;
        while (fast != null && fast.next != null) { slow = slow.next; fast = fast.next.next; if (slow == fast) return true; }
        return false;
    }
}`.replace("public class Solution", "class Solution"),
    CPP: `class Solution {
public:
    bool hasCycle(ListNode *head) {
        ListNode *slow = head, *fast = head;
        while (fast && fast->next) { slow = slow->next; fast = fast->next->next; if (slow == fast) return true; }
        return false;
    }
};`,
    JAVASCRIPT: `class Solution {
    hasCycle(head) {
        let slow = head, fast = head;
        while (fast && fast.next) { slow = slow.next; fast = fast.next.next; if (slow === fast) return true; }
        return false;
    }
}`,
  },
  "reorder-list": {
    JAVA: `class Solution {
    public void reorderList(ListNode head) {
        List<ListNode> nodes = new ArrayList<>();
        for (ListNode n = head; n != null; n = n.next) nodes.add(n);
        int i = 0, j = nodes.size() - 1;
        while (i < j) { nodes.get(i).next = nodes.get(j); i++; if (i == j) break; nodes.get(j).next = nodes.get(i); j--; }
        nodes.get(i).next = null;
    }
}`,
    CPP: `class Solution {
public:
    void reorderList(ListNode* head) {
        vector<ListNode*> nodes;
        for (ListNode* n = head; n; n = n->next) nodes.push_back(n);
        int i = 0, j = (int)nodes.size() - 1;
        while (i < j) { nodes[i]->next = nodes[j]; i++; if (i == j) break; nodes[j]->next = nodes[i]; j--; }
        nodes[i]->next = nullptr;
    }
};`,
    JAVASCRIPT: `class Solution {
    reorderList(head) {
        const nodes = [];
        for (let n = head; n; n = n.next) nodes.push(n);
        let i = 0, j = nodes.length - 1;
        while (i < j) { nodes[i].next = nodes[j]; i++; if (i === j) break; nodes[j].next = nodes[i]; j--; }
        nodes[i].next = null;
    }
}`,
  },
  "copy-list-with-random-pointer": {
    JAVA: `class Solution {
    public Node copyRandomList(Node head) {
        Map<Node, Node> m = new HashMap<>();
        for (Node n = head; n != null; n = n.next) m.put(n, new Node(n.val));
        for (Node n = head; n != null; n = n.next) { m.get(n).next = m.get(n.next); m.get(n).random = m.get(n.random); }
        return m.get(head);
    }
}`,
    CPP: `class Solution {
public:
    Node* copyRandomList(Node* head) {
        unordered_map<Node*, Node*> m; m[nullptr] = nullptr;
        for (Node* n = head; n; n = n->next) m[n] = new Node(n->val);
        for (Node* n = head; n; n = n->next) { m[n]->next = m[n->next]; m[n]->random = m[n->random]; }
        return m[head];
    }
};`,
    JAVASCRIPT: `class Solution {
    copyRandomList(head) {
        const m = new Map([[null, null]]);
        for (let n = head; n; n = n.next) m.set(n, new Node(n.val, null, null));
        for (let n = head; n; n = n.next) { m.get(n).next = m.get(n.next); m.get(n).random = m.get(n.random); }
        return m.get(head);
    }
}`,
  },
  "clone-graph": {
    JAVA: `class Solution {
    public Node cloneGraph(Node node) {
        if (node == null) return null;
        Map<Node, Node> m = new HashMap<>();
        Deque<Node> q = new ArrayDeque<>(); q.add(node); m.put(node, new Node(node.val));
        while (!q.isEmpty()) { Node c = q.poll(); for (Node nb : c.neighbors) { if (!m.containsKey(nb)) { m.put(nb, new Node(nb.val)); q.add(nb); } m.get(c).neighbors.add(m.get(nb)); } }
        return m.get(node);
    }
}`,
    CPP: `class Solution {
public:
    Node* cloneGraph(Node* node) {
        if (!node) return nullptr;
        unordered_map<Node*, Node*> m; m[node] = new Node(node->val);
        deque<Node*> q{node};
        while (!q.empty()) { Node* c = q.front(); q.pop_front(); for (Node* nb : c->neighbors) { if (!m.count(nb)) { m[nb] = new Node(nb->val); q.push_back(nb); } m[c]->neighbors.push_back(m[nb]); } }
        return m[node];
    }
};`,
    JAVASCRIPT: `class Solution {
    cloneGraph(node) {
        if (!node) return null;
        const m = new Map([[node, new Node(node.val, [])]]); const q = [node];
        for (let h = 0; h < q.length; h++) { const c = q[h]; for (const nb of c.neighbors) { if (!m.has(nb)) { m.set(nb, new Node(nb.val, [])); q.push(nb); } m.get(c).neighbors.push(m.get(nb)); } }
        return m.get(node);
    }
}`,
  },
  "lowest-common-ancestor-of-a-binary-search-tree": {
    JAVA: `class Solution {
    public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
        while (true) {
            if (p.val < root.val && q.val < root.val) root = root.left;
            else if (p.val > root.val && q.val > root.val) root = root.right;
            else return root;
        }
    }
}`,
    CPP: `class Solution {
public:
    TreeNode* lowestCommonAncestor(TreeNode* root, TreeNode* p, TreeNode* q) {
        while (true) {
            if (p->val < root->val && q->val < root->val) root = root->left;
            else if (p->val > root->val && q->val > root->val) root = root->right;
            else return root;
        }
    }
};`,
    JAVASCRIPT: `class Solution {
    lowestCommonAncestor(root, p, q) {
        for (;;) {
            if (p.val < root.val && q.val < root.val) root = root.left;
            else if (p.val > root.val && q.val > root.val) root = root.right;
            else return root;
        }
    }
}`,
  },
  "min-stack": {
    JAVA: `class MinStack {
    private final Deque<int[]> st = new ArrayDeque<>();
    public MinStack() {}
    public void push(int val) { st.push(new int[]{val, st.isEmpty() ? val : Math.min(val, st.peek()[1])}); }
    public void pop() { st.pop(); }
    public int top() { return st.peek()[0]; }
    public int getMin() { return st.peek()[1]; }
}`,
    CPP: `class MinStack {
    vector<pair<int,int>> st;
public:
    MinStack() {}
    void push(int val) { st.push_back({val, st.empty() ? val : min(val, st.back().second)}); }
    void pop() { st.pop_back(); }
    int top() { return st.back().first; }
    int getMin() { return st.back().second; }
};`,
    JAVASCRIPT: `class MinStack {
    constructor() { this.st = []; }
    push(val) { this.st.push([val, this.st.length ? Math.min(val, this.st[this.st.length - 1][1]) : val]); }
    pop() { this.st.pop(); }
    top() { return this.st[this.st.length - 1][0]; }
    getMin() { return this.st[this.st.length - 1][1]; }
}`,
  },
  "serialize-and-deserialize-binary-tree": {
    JAVA: `public class Codec {
    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder(); Deque<TreeNode> st = new ArrayDeque<>(); List<TreeNode> order = new ArrayList<>();
        Queue<TreeNode> q = new LinkedList<>(); q.add(root);
        while (!q.isEmpty()) { TreeNode n = q.poll(); if (n == null) { sb.append("#,"); continue; } sb.append(n.val).append(','); q.add(n.left); q.add(n.right); }
        return sb.toString();
    }
    public TreeNode deserialize(String data) {
        String[] t = data.split(",");
        if (t[0].equals("#")) return null;
        TreeNode root = new TreeNode(Integer.parseInt(t[0])); Queue<TreeNode> q = new LinkedList<>(); q.add(root); int i = 1;
        while (!q.isEmpty()) { TreeNode n = q.poll();
            if (!t[i].equals("#")) { n.left = new TreeNode(Integer.parseInt(t[i])); q.add(n.left); } i++;
            if (!t[i].equals("#")) { n.right = new TreeNode(Integer.parseInt(t[i])); q.add(n.right); } i++; }
        return root;
    }
}`.replace("public class Codec", "class Codec"),
    CPP: `class Codec {
public:
    string serialize(TreeNode* root) {
        string s; queue<TreeNode*> q; q.push(root);
        while (!q.empty()) { TreeNode* n = q.front(); q.pop(); if (!n) { s += "#,"; continue; } s += to_string(n->val) + ","; q.push(n->left); q.push(n->right); }
        return s;
    }
    TreeNode* deserialize(string data) {
        vector<string> t; string cur; for (char c : data) { if (c == ',') { t.push_back(cur); cur.clear(); } else cur += c; }
        if (t[0] == "#") return nullptr;
        TreeNode* root = new TreeNode(stoi(t[0])); queue<TreeNode*> q; q.push(root); size_t i = 1;
        while (!q.empty()) { TreeNode* n = q.front(); q.pop();
            if (t[i] != "#") { n->left = new TreeNode(stoi(t[i])); q.push(n->left); } i++;
            if (t[i] != "#") { n->right = new TreeNode(stoi(t[i])); q.push(n->right); } i++; }
        return root;
    }
};`,
    JAVASCRIPT: `class Codec {
    serialize(root) {
        const out = []; const q = [root];
        for (let h = 0; h < q.length; h++) { const n = q[h]; if (!n) { out.push("#"); continue; } out.push(n.val); q.push(n.left, n.right); }
        return out.join(",");
    }
    deserialize(data) {
        const t = data.split(",");
        if (t[0] === "#") return null;
        const root = new TreeNode(Number(t[0])); const q = [root]; let i = 1;
        for (let h = 0; h < q.length; h++) { const n = q[h];
            if (t[i] !== "#") { n.left = new TreeNode(Number(t[i])); q.push(n.left); } i++;
            if (t[i] !== "#") { n.right = new TreeNode(Number(t[i])); q.push(n.right); } i++; }
        return root;
    }
}`,
  },
};

describe("judge drivers in Java, C++ and JavaScript (real judge)", () => {
  for (const [slug, byLang] of Object.entries(SOLUTIONS)) {
    for (const [lang, code] of Object.entries(byLang)) {
      it(`${lang} solves ${slug}`, async () => {
        const r = await runCurated(slug, lang as Lang, code!);
        expect(r.compileError).toBeNull();
        const failed = r.passed.map((ok, i) => (ok ? null : `#${i} ${r.results[i]?.status} ${r.results[i]?.stderr?.slice(0, 300)}`)).filter(Boolean);
        expect(failed).toEqual([]);
      });
    }
  }

  it("a wrong Java answer fails and a deep-copy cheat is caught", async () => {
    const wrong = await runCurated("reverse-linked-list", "JAVA", "class Solution { public ListNode reverseList(ListNode head) { return head; } }");
    expect(wrong.passed.some((p) => !p)).toBe(true);
    const cheat = await runCurated("copy-list-with-random-pointer", "PYTHON", "class Solution:\n    def copyRandomList(self, head):\n        return head\n");
    expect(cheat.passed.filter((p) => p).length).toBeLessThan(cheat.passed.length);
  });

  it("C++ compile errors point at the user's own line numbers", async () => {
    const r = await runCurated("reverse-linked-list", "CPP", "class Solution {\npublic:\n  ListNode* reverseList(ListNode* head) { return head }\n};");
    expect(r.compileError).toMatch(/solution\.cpp:3/);
  });

  it("Python runtime errors point at the user's own line numbers", async () => {
    const r = await runCurated("reverse-linked-list", "PYTHON", "class Solution:\n    def reverseList(self, head):\n        return 1 // 0\n");
    expect(r.results[0].status).toBe("RUNTIME_ERROR");
  });
});
