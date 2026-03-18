interface DeckPositionMapperProps {
  assignments: { plate_id: number; role: string; label?: string }[];
  positionMapping: Record<string, string>;
  onChange: (mapping: Record<string, string>) => void;
}

const DECK_POSITIONS = ["Position 1", "Position 2", "Position 3", "Position 4"];

export function DeckPositionMapper({
  assignments,
  positionMapping,
  onChange,
}: DeckPositionMapperProps) {
  const assignToPosition = (plateId: number, position: string) => {
    const updated = { ...positionMapping };
    // Remove plate from any existing position
    for (const [key, val] of Object.entries(updated)) {
      if (val === String(plateId)) {
        delete updated[key];
      }
    }
    // Assign to new position
    updated[position] = String(plateId);
    onChange(updated);
  };

  const getPlateAtPosition = (position: string) => {
    const plateIdStr = positionMapping[position];
    if (!plateIdStr) return null;
    const plateId = parseInt(plateIdStr, 10);
    return assignments.find((a) => a.plate_id === plateId) ?? null;
  };

  return (
    <div className="space-y-3">
      <span className="text-sm font-medium text-gray-700">
        Deck Positions
      </span>
      <div className="grid grid-cols-2 gap-3">
        {DECK_POSITIONS.map((pos) => {
          const plate = getPlateAtPosition(pos);
          return (
            <div
              key={pos}
              className={`rounded-lg border-2 border-dashed p-4 text-center ${
                plate
                  ? "border-lab-400 bg-lab-50"
                  : "border-gray-300 bg-gray-50"
              }`}
            >
              <div className="text-xs font-medium text-gray-500">{pos}</div>
              {plate ? (
                <div className="mt-1">
                  <span className="text-sm font-medium text-lab-700">
                    {plate.label || `Plate ${plate.plate_id}`}
                  </span>
                  <span className="ml-1 text-xs text-gray-500">
                    ({plate.role})
                  </span>
                </div>
              ) : (
                <select
                  value=""
                  onChange={(e) => {
                    if (e.target.value) {
                      assignToPosition(parseInt(e.target.value, 10), pos);
                    }
                  }}
                  className="mt-1 w-full rounded border border-gray-300 px-2 py-1 text-xs"
                >
                  <option value="">— assign plate —</option>
                  {assignments
                    .filter(
                      (a) =>
                        !Object.values(positionMapping).includes(
                          String(a.plate_id),
                        ),
                    )
                    .map((a) => (
                      <option key={a.plate_id} value={a.plate_id}>
                        {a.label || `Plate ${a.plate_id}`} ({a.role})
                      </option>
                    ))}
                </select>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
