import type { StepDefinition } from "../../types/protocol";

interface TransferRuleBuilderProps {
  step: StepDefinition;
  index: number;
  onChange: (index: number, step: StepDefinition) => void;
}

export function TransferRuleBuilder({
  step,
  index,
  onChange,
}: TransferRuleBuilderProps) {
  const update = (patch: Partial<StepDefinition>) => {
    onChange(index, { ...step, ...patch });
  };

  return (
    <div className="grid grid-cols-5 gap-2">
      <label className="block">
        <span className="text-xs text-gray-500">Source Well</span>
        <input
          type="text"
          value={step.source_well ?? ""}
          onChange={(e) => update({ source_well: e.target.value.toUpperCase() })}
          placeholder="A01"
          className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1 text-sm"
        />
      </label>
      <label className="block">
        <span className="text-xs text-gray-500">Target Well</span>
        <input
          type="text"
          value={step.target_well ?? ""}
          onChange={(e) => update({ target_well: e.target.value.toUpperCase() })}
          placeholder="A01"
          className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1 text-sm"
        />
      </label>
      <label className="block">
        <span className="text-xs text-gray-500">Volume (µL)</span>
        <input
          type="number"
          min={0.1}
          step="any"
          value={step.volume_ul}
          onChange={(e) => update({ volume_ul: parseFloat(e.target.value) || 0 })}
          className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1 text-sm"
        />
      </label>
      <label className="block">
        <span className="text-xs text-gray-500">Liquid Type</span>
        <input
          type="text"
          value={step.liquid_type ?? "aqueous"}
          onChange={(e) => update({ liquid_type: e.target.value })}
          className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1 text-sm"
        />
      </label>
      <label className="block">
        <span className="text-xs text-gray-500">Tip Strategy</span>
        <select
          value={step.tip_strategy ?? "new_tip"}
          onChange={(e) => update({ tip_strategy: e.target.value })}
          className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1 text-sm"
        >
          <option value="new_tip">New Tip</option>
          <option value="reuse_tip">Reuse Tip</option>
          <option value="wash_tip">Wash Tip</option>
        </select>
      </label>
    </div>
  );
}
