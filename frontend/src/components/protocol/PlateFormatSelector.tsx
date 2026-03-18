interface PlateFormatSelectorProps {
  value: string[];
  onChange: (formats: string[]) => void;
}

const FORMATS = [
  { value: "96", label: "96-well" },
  { value: "384", label: "384-well" },
];

export function PlateFormatSelector({
  value,
  onChange,
}: PlateFormatSelectorProps) {
  const handleToggle = (fmt: string) => {
    if (value.includes(fmt)) {
      onChange(value.filter((f) => f !== fmt));
    } else {
      onChange([...value, fmt]);
    }
  };

  return (
    <div className="flex gap-2">
      {FORMATS.map((fmt) => (
        <button
          key={fmt.value}
          type="button"
          onClick={() => handleToggle(fmt.value)}
          className={`rounded-md border px-3 py-1.5 text-sm font-medium transition-colors ${
            value.includes(fmt.value)
              ? "border-lab-600 bg-lab-50 text-lab-700"
              : "border-gray-300 text-gray-500 hover:border-gray-400"
          }`}
        >
          {fmt.label}
        </button>
      ))}
    </div>
  );
}
