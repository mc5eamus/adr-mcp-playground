interface PlateAssignmentPanelProps {
  assignments: { plate_id: number; role: string; label?: string }[];
  onChange: (
    assignments: { plate_id: number; role: string; label?: string }[],
  ) => void;
}

const ROLES = ["source", "target", "reagent", "control", "waste"];

export function PlateAssignmentPanel({
  assignments,
  onChange,
}: PlateAssignmentPanelProps) {
  const addAssignment = () => {
    onChange([
      ...assignments,
      { plate_id: assignments.length + 1, role: "source", label: "" },
    ]);
  };

  const removeAssignment = (index: number) => {
    onChange(assignments.filter((_, i) => i !== index));
  };

  const updateAssignment = (
    index: number,
    patch: Partial<(typeof assignments)[number]>,
  ) => {
    const updated = [...assignments];
    updated[index] = { ...updated[index]!, ...patch };
    onChange(updated);
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-700">
          Plate Assignments ({assignments.length})
        </span>
        <button
          type="button"
          onClick={addAssignment}
          className="rounded border border-lab-600 px-3 py-1 text-xs font-medium text-lab-600 hover:bg-lab-50"
        >
          + Add Plate
        </button>
      </div>
      {assignments.map((a, i) => (
        <div
          key={i}
          className="flex items-center gap-3 rounded border border-gray-200 bg-gray-50 p-2"
        >
          <label className="block flex-1">
            <span className="text-xs text-gray-500">Label</span>
            <input
              type="text"
              value={a.label ?? ""}
              onChange={(e) => updateAssignment(i, { label: e.target.value })}
              placeholder={`Plate ${i + 1}`}
              className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1 text-sm"
            />
          </label>
          <label className="block w-32">
            <span className="text-xs text-gray-500">Role</span>
            <select
              value={a.role}
              onChange={(e) => updateAssignment(i, { role: e.target.value })}
              className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1 text-sm"
            >
              {ROLES.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
          </label>
          <button
            type="button"
            onClick={() => removeAssignment(i)}
            className="mt-4 text-xs text-red-500 hover:text-red-700"
          >
            Remove
          </button>
        </div>
      ))}
      {assignments.length === 0 && (
        <p className="text-sm text-gray-400">
          No plates assigned. Add plates to define the deck layout.
        </p>
      )}
    </div>
  );
}
