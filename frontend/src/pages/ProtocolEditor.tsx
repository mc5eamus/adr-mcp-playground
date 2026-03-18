import { useState } from "react";
import {
  useCreateProtocol,
  useDeleteProtocol,
  useProtocols,
  useUpdateProtocol,
} from "../api/protocols";
import { PlateFormatSelector } from "../components/protocol/PlateFormatSelector";
import { StepList } from "../components/protocol/StepList";
import type { ProtocolCreate, StepDefinition } from "../types/protocol";

const EMPTY_FORM: ProtocolCreate = {
  name: "",
  description: "",
  supported_plate_formats: ["96"],
  liquid_classes: ["aqueous"],
  step_definitions: [],
};

export default function ProtocolEditor() {
  const { data: protocols, isLoading, isError } = useProtocols();
  const createMutation = useCreateProtocol();
  const updateMutation = useUpdateProtocol();
  const deleteMutation = useDeleteProtocol();

  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<ProtocolCreate>({ ...EMPTY_FORM });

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

  const handleEdit = (p: (typeof protocols extends (infer T)[] | undefined ? T : never)) => {
    setEditingId(p.id);
    setForm({
      name: p.name,
      description: p.description,
      supported_plate_formats: p.supportedPlateFormats,
      liquid_classes: p.liquidClasses,
      validation_rules: p.validationRules,
      step_definitions: p.stepDefinitions,
    });
    setIsFormOpen(true);
  };

  const resetForm = () => {
    setIsFormOpen(false);
    setEditingId(null);
    setForm({ ...EMPTY_FORM, step_definitions: [] });
  };

  if (isLoading) return <div className="text-gray-500">Loading protocols…</div>;
  if (isError) return <div className="text-red-500">Failed to load protocols.</div>;

  return (
    <div>
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">Protocols</h2>
        <button
          onClick={() => {
            resetForm();
            setIsFormOpen(true);
          }}
          className="rounded-md bg-lab-600 px-4 py-2 text-sm font-medium text-white hover:bg-lab-700"
        >
          New Protocol
        </button>
      </div>

      {isFormOpen && (
        <form
          onSubmit={handleSubmit}
          className="mt-4 space-y-4 rounded-lg border border-gray-200 bg-white p-4"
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
              <span className="text-sm font-medium text-gray-700">
                Description
              </span>
              <input
                type="text"
                value={form.description}
                onChange={(e) =>
                  setForm((f) => ({ ...f, description: e.target.value }))
                }
                className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm"
              />
            </label>
          </div>

          <div>
            <span className="text-sm font-medium text-gray-700">
              Supported Plate Formats
            </span>
            <div className="mt-1">
              <PlateFormatSelector
                value={form.supported_plate_formats ?? []}
                onChange={(formats) =>
                  setForm((f) => ({ ...f, supported_plate_formats: formats }))
                }
              />
            </div>
          </div>

          <StepList
            steps={form.step_definitions ?? []}
            onChange={(steps: StepDefinition[]) =>
              setForm((f) => ({ ...f, step_definitions: steps }))
            }
          />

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
                Version
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
                Status
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
                Steps
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
                Formats
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200 bg-white">
            {protocols?.map((p) => (
              <tr key={p.id}>
                <td className="px-4 py-3 text-sm text-gray-900">{p.name}</td>
                <td className="px-4 py-3 text-sm text-gray-500">v{p.version}</td>
                <td className="px-4 py-3 text-sm">
                  <span
                    className={`inline-block rounded-full px-2 py-0.5 text-xs font-medium ${
                      p.approvalState === "approved"
                        ? "bg-green-100 text-green-700"
                        : p.approvalState === "rejected"
                          ? "bg-red-100 text-red-700"
                          : p.approvalState === "pending_review"
                            ? "bg-yellow-100 text-yellow-700"
                            : "bg-gray-100 text-gray-600"
                    }`}
                  >
                    {p.approvalState.replace("_", " ")}
                  </span>
                </td>
                <td className="px-4 py-3 text-sm text-gray-500">
                  {p.stepDefinitions.length}
                </td>
                <td className="px-4 py-3 text-sm text-gray-500">
                  {p.supportedPlateFormats.join(", ")}
                </td>
                <td className="px-4 py-3 text-right text-sm">
                  <button
                    onClick={() => handleEdit(p)}
                    className="mr-2 text-lab-600 hover:text-lab-800"
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => deleteMutation.mutate(p.id)}
                    className="text-red-500 hover:text-red-700"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
            {protocols?.length === 0 && (
              <tr>
                <td
                  colSpan={6}
                  className="px-4 py-6 text-center text-sm text-gray-400"
                >
                  No protocols yet. Create one to get started.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
