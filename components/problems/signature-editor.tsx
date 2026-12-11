"use client";

import { useId, useState } from "react";
import { Plus, X } from "lucide-react";
import { FUNCTION_TYPES, isFunctionSig, PARAM_ONLY, validateSig, type FunctionSig, type ProblemSig, type ReturnType, type ValueType } from "@/lib/judge/spec";
import { Button, Field, inputClass, monoInputClass } from "@/components/ui/form";

function TypeSelect({ id, value, onChange, label, allowVoid = false, paramOnly = true }: { id?: string; value: string; onChange: (t: string) => void; label: string; allowVoid?: boolean; paramOnly?: boolean }) {
  return (
    <select id={id} value={value} onChange={(e) => onChange(e.target.value)} aria-label={label} className={`${inputClass} font-mono`}>
      {allowVoid && <option value="void">void</option>}
      {FUNCTION_TYPES.filter((t) => paramOnly || !PARAM_ONLY.includes(t)).map((t) => (
        <option key={t} value={t}>
          {t}
        </option>
      ))}
    </select>
  );
}

export const EMPTY_SPEC: FunctionSig = { name: "", params: [{ name: "", type: "int" }], returnType: "int" };

export function SignatureEditor({ value, onChange, errors }: { value: ProblemSig; onChange: (v: ProblemSig) => void; errors: Record<string, string> }) {
  const uid = useId();
  const fid = (name: string) => `${uid}${name}`;
  const simple = isFunctionSig(value);
  const [json, setJson] = useState(() => JSON.stringify(value, null, 2));
  const [jsonError, setJsonError] = useState<string | null>(null);
  const [advanced, setAdvanced] = useState(!simple);

  function setSig(next: FunctionSig) {
    onChange(next);
    setJson(JSON.stringify(next, null, 2));
  }

  function onJson(text: string) {
    setJson(text);
    try {
      const parsed = JSON.parse(text) as ProblemSig;
      const err = validateSig(parsed);
      setJsonError(err);
      if (!err) onChange(parsed);
    } catch {
      setJsonError("Not valid JSON");
    }
  }

  if (advanced || !simple) {
    return (
      <div className="space-y-3">
        <Field
          label="Signature (JSON)"
          htmlFor={fid("json")}
          error={jsonError ?? errors["functionSpec"]}
          hint={
            <>
              Function: <code className="font-mono">{`{"name","params":[{"name","type"}],"returnType"}`}</code>. In-place: returnType <code className="font-mono">void</code> plus{" "}
              <code className="font-mono">outputParam</code>. Design class: <code className="font-mono">{`{"kind":"class","className","constructorParams","methods":[...]}`}</code>. Codec:{" "}
              <code className="font-mono">{`{"kind":"roundtrip","className","encode","decode","valueType"}`}</code>.
            </>
          }
        >
          <textarea id={fid("json")} rows={14} spellCheck={false} value={json} onChange={(e) => onJson(e.target.value)} className={monoInputClass} aria-invalid={Boolean(jsonError)} />
        </Field>
        {simple && (
          <Button variant="ghost" onClick={() => setAdvanced(false)} disabled={Boolean(jsonError)}>
            Back to the form
          </Button>
        )}
        <p className="text-xs text-ink-muted">Supported types: {FUNCTION_TYPES.join(", ")}.</p>
      </div>
    );
  }

  const fn = value as FunctionSig;
  const setParam = (i: number, patch: Partial<FunctionSig["params"][number]>) => setSig({ ...fn, params: fn.params.map((p, j) => (j === i ? { ...p, ...patch } : p)) });
  return (
    <div className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <Field label="Function name" htmlFor={fid("fn-name")} error={errors["functionSpec.name"]}>
          <input id={fid("fn-name")} value={fn.name} onChange={(e) => setSig({ ...fn, name: e.target.value })} placeholder="twoSum" className={`${inputClass} font-mono`} aria-invalid={Boolean(errors["functionSpec.name"])} />
        </Field>
        <Field label="Return type" htmlFor={fid("fn-return")}>
          <TypeSelect id={fid("fn-return")} value={fn.returnType} allowVoid paramOnly={false} onChange={(t) => setSig({ ...fn, returnType: t as ReturnType, outputParam: t === "void" ? (fn.outputParam ?? 0) : undefined })} label="Return type" />
        </Field>
        {fn.returnType === "void" && (
          <Field label="Answer is the final state of" htmlFor={fid("fn-out")} hint="In-place problems return nothing; the judge reads this parameter afterwards.">
            <select id={fid("fn-out")} value={fn.outputParam ?? 0} onChange={(e) => setSig({ ...fn, outputParam: Number(e.target.value) })} className={`${inputClass} font-mono`}>
              {fn.params.map((p, i) => (
                <option key={i} value={i}>
                  {p.name || `parameter ${i + 1}`}
                </option>
              ))}
            </select>
          </Field>
        )}
      </div>
      <div className="space-y-2">
        <p className="text-xs font-medium text-ink-2">Parameters</p>
        {fn.params.map((p, i) => (
          <div key={i} className="flex items-start gap-2">
            <div className="flex-1">
              <input value={p.name} onChange={(e) => setParam(i, { name: e.target.value })} placeholder="nums" aria-label={`Parameter ${i + 1} name`} className={`${inputClass} font-mono`} aria-invalid={Boolean(errors[`functionSpec.params.${i}.name`])} />
              {errors[`functionSpec.params.${i}.name`] && <p className="mt-1 text-xs text-critical">{errors[`functionSpec.params.${i}.name`]}</p>}
            </div>
            <div className="w-40">
              <TypeSelect value={p.type} onChange={(type) => setParam(i, { type: type as ValueType })} label={`Parameter ${i + 1} type`} />
            </div>
            <button type="button" onClick={() => setSig({ ...fn, params: fn.params.filter((_, j) => j !== i) })} className="mt-1.5 rounded p-1 text-ink-muted hover:bg-surface-2 hover:text-ink" aria-label={`Remove parameter ${i + 1}`}>
              <X className="size-4" />
            </button>
          </div>
        ))}
        <div className="flex gap-2">
          <Button variant="secondary" disabled={fn.params.length >= 10} onClick={() => setSig({ ...fn, params: [...fn.params, { name: "", type: "int" }] })}>
            <Plus className="size-4" aria-hidden />
            Add parameter
          </Button>
          <Button variant="ghost" onClick={() => setAdvanced(true)}>
            Edit as JSON (design classes, codecs)
          </Button>
        </div>
      </div>
      <p className="text-xs text-ink-muted">
        Tests give one argument per line as JSON. Linked lists, trees, graphs and nodes use LeetCode&apos;s conventions (e.g. a tree is its level-order list with nulls).
      </p>
    </div>
  );
}
