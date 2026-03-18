import { useState } from "react";
import {
  useCreatePlateTemplate,
  useDeletePlateTemplate,
  usePlateTemplates,
  useUpdatePlateTemplate,
} from "../api/plate-templates";
import type { PlateFormatType, PlateTemplate, PlateTemplateCreate } from "../types/plate-template";

const EMPTY_FORM: PlateTemplateCreate = {
  name: "",
  format_type: "96",
  row_count: 8,
  column_count: 12,
  max_volume_per_well_ul: 200,
};

export default function PlateTemplateManager() {
  const { data: templates, isLoading, isError } = usePlateTemplates();
  const createMutation = useCreatePlateTemplate();
  const updateMutation = useUpdatePlateTemplate();
  const deleteMutation = useDeletePlateTemplate();

  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<PlateTemplateCreate>({ ...EMPTY_FORM });

  const handleFormatChange = (formatType: PlateFormatType) => {
    const isWell96 = formatType === "96";
    setForm((f) => ({
      ...f,
      format_type: formatType,
      row_count: isWell96 ? 8 : 16,
      column_count: isWell96 ? 12 : 24,
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (editingId) {
      updateMutation.mutate(
        { id: editingId, body: form },
        { onSuccess: () => resetForm() },
      );
    } else {
      createMutation.mutate(form, { onSuccess: () => resetForm() });
    }
  };

  const handleEdit = (t: PlateTemplate) => {
    setEditingId(t.id);
    setForm({
      name: t.name,
      format_type: t.formatType,
      row_count: t.rowCount,
      column_count: t.columnCount,
      max_volume_per_well_ul: t.maxVolumePerWellUl,
    });
    setIsFormOpen(true);
  };

  const resetForm = () => {
    setIsFormOpen(false);
    setEditingId(null);
    setForm({ ...EMPTY_FORM });
  };

  if (isLoading) return <div className="text-gray-500">Loading templates…</div>;
  if (isError) return <div className="text-red-500">Failed to load templates.</div>;

  return (
    <div>
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">Plate Templates</h2>
        <button
          onClick={() => {
            resetForm();
            setIsFormOpen(true);
          }}
          className="rounded-md bg-lab-600 px-4 py-2 text-sm font-medium text-white hover:bg-lab-700"
        >
          New Template
        </button>
      </div>

      {isFormOpen && (
        <form
          onSubmit={handleSubmit}
          className="mt-4 rounded-lg border border-gray-200 bg-white p-4 space-y-3"
        >
          <div className="grid grid-cols-2 gap-4">
            <label className="block">
              <span className="text-sm font-medium text-gray-700">Name</span>
              <input
                type="text"
                required
                value={form.name}
                onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm"
              />
            </label>
            <label className="block">
              <span className="text-sm font-medium text-gray-700">Format</span>
              <select
                value={form.format_type}
                onChange={(e) =>
                  handleFormatChange(e.target.value as PlateFormatType)
                }
                className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm"
              >
                <option value="96">96-well</option>
                <option value="384">384-well</option>
              </select>
            </label>
            <label className="block">
              <span className="text-sm font-medium text-gray-700">
                Max Volume (µL)
              </span>
              <input
                type="number"
                required
                min={0.1}
                step="any"
                value={form.max_volume_per_well_ul}
                onChange={(e) =>
                  setForm((f) => ({
                    ...f,
                    max_volume_per_well_ul: parseFloat(e.target.value),
                  }))
                }
                className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm"
              />
            </label>
          </div>
          <div className="flex gap-2">
            <button
              type="submit"
              className="rounded-md bg-lab-600 px-4 py-2 text-sm font-medium text-white hover:bg-lab-700"
            >
              {editingId ? "Update" : "Create"}
            </button>
            <button
              type="button"
              onClick={resetForm}
              className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      <div className="mt-6">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
                Name
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
                Format
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
                Wells
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
                Max Vol (µL)
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200 bg-white">
            {templates?.map((t) => (
              <tr key={t.id}>
                <td className="px-4 py-3 text-sm text-gray-900">{t.name}</td>
                <td className="px-4 py-3 text-sm text-gray-500">
                  {t.formatType}-well
                </td>
                <td className="px-4 py-3 text-sm text-gray-500">
                  {t.rowCount} × {t.columnCount}
                </td>
                <td className="px-4 py-3 text-sm text-gray-500">
                  {t.maxVolumePerWellUl}
                </td>
                <td className="px-4 py-3 text-right text-sm">
                  <button
                    onClick={() => handleEdit(t)}
                    className="mr-2 text-lab-600 hover:text-lab-800"
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => deleteMutation.mutate(t.id)}
                    className="text-red-500 hover:text-red-700"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
            {templates?.length === 0 && (
              <tr>
                <td
                  colSpan={5}
                  className="px-4 py-6 text-center text-sm text-gray-400"
                >
                  No plate templates yet. Create one to get started.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
