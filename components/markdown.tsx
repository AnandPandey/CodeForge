import ReactMarkdown from "react-markdown";
import type { PluggableList } from "unified";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import { remarkAttention } from "@/lib/markdown-attention";
import { ExpressionTokens, isComplexity } from "@/components/code-tokens";

/**
 * Renders Markdown (with GFM tables and $math$). Raw HTML in the source is NOT
 * rendered (react-markdown escapes it), and unsafe URLs such as javascript: are
 * stripped by react-markdown's default urlTransform — so imported content
 * cannot inject scripts.
 *
 * `highlight` adds reading aids for problem text: attention words (must, at most,
 * do not, O(n) ...) get semantic colors and inline code is syntax-colored.
 */
export function Markdown({ children, className = "", highlight = false }: { children: string | null | undefined; className?: string; highlight?: boolean }) {
  if (!children) return null;
  const remarkPlugins: PluggableList = highlight ? [remarkGfm, remarkMath, remarkAttention] : [remarkGfm, remarkMath];
  return (
    <div className={`prose-cf ${className}`}>
      <ReactMarkdown
        remarkPlugins={remarkPlugins}
        rehypePlugins={[[rehypeKatex, { throwOnError: false, strict: false }]]}
        components={{
          a: ({ href, children: c }) => (
            <a href={href} target="_blank" rel="noopener noreferrer nofollow">
              {c}
            </a>
          ),
          code: ({ className: cls, children: c, ...props }) => {
            // react-markdown passes the hast `node`; keep it off the DOM element.
            const { node, ...rest } = props as typeof props & { node?: unknown };
            void node;
            const text = typeof c === "string" ? c : null;
            const inline = highlight && !cls && text !== null && !text.includes("\n");
            if (!inline) return <code className={cls} {...rest}>{c}</code>;
            return isComplexity(text) ? (
              <code className="code-cplx" {...rest}>{text}</code>
            ) : (
              <code {...rest}><ExpressionTokens text={text} /></code>
            );
          },
        }}
      >
        {children}
      </ReactMarkdown>
    </div>
  );
}
