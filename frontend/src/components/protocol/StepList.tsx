import type { StepDefinition } from "../../types/protocol";
import { TransferRuleBuilder } from "./TransferRuleBuilder";

interface StepListProps {
  steps: StepDefinition[];
  onChange: (steps: StepDefinition[]) => void;
}

const EMPTY_STEP: StepDefinition = {
  source_well: "",
  target_well: "",
  volume_ul: 50,
  liquid_type: "aqueous",
  tip_strategy: "new_tip",
};

export function StepList({ steps, onChange }: StepListProps) {
  const handleStepChange = (index: number, step: StepDefinition) => {
    const updated = [...steps];
    updated[index] = step;
    onChange(updated);
  };

  const addStep = () => {
    onChange([...steps, { ...EMPTY_STEP }]);
  };

  const removeStep = (index: number) => {
    onChange(steps.filter((_, i) => i !== index));
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-700">
          Transfer Steps ({steps.length})
        </span>
        <button
          type="button"
          onClick={addStep}
          className="rounded border border-lab-600 px-3 py-1 text-xs font-medium text-lab-600 hover:bg-lab-50"
        >
          + Add Step
        </button>
      </div>
      {steps.length === 0 && (
        <p className="text-sm text-gray-400">
          No steps yet. Click &quot;Add Step&quot; to define transfers.
        </p>
      )}
      {steps.map((step, i) => (
        <div
          key={i}
          className="rounded border border-gray-200 bg-gray-50 p-3"
        >
          <div className="mb-2 flex items-center justify-between">
            <span className="text-xs font-semibold text-gray-500">
              Step {i + 1}
            </span>
            <button
              type="button"
              onClick={() => removeStep(i)}
              className="text-xs text-red-500 hover:text-red-700"
            >
              Remove
            </button>
          </div>
          <TransferRuleBuilder
            step={step}
            index={i}
            onChange={handleStepChange}
          />
        </div>
      ))}
    </div>
  );
}
