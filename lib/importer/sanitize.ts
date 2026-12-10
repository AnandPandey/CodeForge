import sanitizeHtml from "sanitize-html";

/**
 * Sanitizes uploaded contest HTML for display. Removes scripts, event handlers,
 * iframes, forms, external resources (except images) and javascript: URLs.
 * Uploaded HTML is never executed; this is used for the "original HTML"
 * preview, which is additionally shown in a sandboxed iframe with a strict CSP.
 */
export function sanitizeImportedHtml(html: string) {
  return sanitizeHtml(html, {
    allowedTags: sanitizeHtml.defaults.allowedTags.concat(["img", "h1", "h2", "sup", "sub", "span", "pre", "code", "table", "thead", "tbody", "tr", "th", "td"]),
    allowedAttributes: {
      a: ["href", "title"],
      img: ["src", "alt", "width", "height"],
      td: ["colspan", "rowspan"],
      th: ["colspan", "rowspan"],
      "*": ["class"],
    },
    allowedSchemes: ["http", "https", "mailto"],
    allowedSchemesByTag: { img: ["data"] },
    allowProtocolRelative: false,
    disallowedTagsMode: "discard",
  });
}
