import { Fragment } from "react";

const TOKEN = /("[^"\n]*"|'[^'\n]*')|(\b\d+(?:\.\d+)?(?:\^-?\d+|e\d+)?\b)|(\b(?:true|false|null|None|True|False|undefined)\b)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|==|!=|&&|\|\||[<>=!+\-*/%&|^~])/g;

/** Colors the parts of a short inline expression such as `1 <= nums.length <= 10^5`. */
export function ExpressionTokens({ text }: { text: string }) {
  const parts: React.ReactNode[] = [];
  let last = 0;
  let i = 0;
  for (const m of text.matchAll(TOKEN)) {
    const idx = m.index ?? 0;
    if (idx > last) parts.push(text.slice(last, idx));
    // Groups: 1 string, 2 number, 3 literal keyword, 4 identifier, 5 operator.
    const cls = m[1] ? "tok-str" : m[2] ? "tok-num" : m[3] ? "tok-kw" : m[4] ? "tok-var" : "tok-op";
    parts.push(<span key={i++} className={cls}>{m[0]}</span>);
    last = idx + m[0].length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return <Fragment>{parts}</Fragment>;
}

export const isComplexity = (text: string) => /^[OΘΩ]\(.*\)$/.test(text.trim());
