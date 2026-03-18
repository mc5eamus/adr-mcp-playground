import { useState } from "react";
import { useProtocols } from "../api/protocols";
import { useCreateRun, useAssignPlates, useAssignDevice } from "../api/runs";
import { PlateAssignmentPanel } from "../components/run/PlateAssignmentPanel";
import { DeckPositionMapper } from "../components/run/DeckPositionMapper";
import { WellMappingView } from "../components/run/WellMappingView";
import { useNotificationStore } from "../stores/notification-store";

export default function RunSetup() {
  const { data: protocols, isLoading: isLoadingProtocols } = useProtocols();
  const createRun = useCreateRun();
  const assignPlates = useAssignPlates();
  const assignDevice = useAssignDevice();
  const addNotification = useNotificationStore((s) => s.addNotification);

  const [selectedProtocolId, setSelectedProtocolId] = useState<number | null>(null);
  const [operator, setOperator] = useState("");
  const [deviceId, setDeviceId] = useState("");
  const [assignments, setAssignments] = useState<
    { plate_id: number; role: string; label?: string }[]
  >([]);
  const [positionMapping, setPositionMapping] = useState<Record<string, string>>({});
  const [createdRunId, setCreatedRunId] = useState<number | null>(null);

  const selectedProtocol = protocols?.find((p) => p.id === selectedProtocolId);

  // Extract source/target wells from protocol step definitions for preview
  const sourceWells = selectedProtocol?.stepDefinitions
    .filter((s) => s.source_well)
    .map((s) => s.source_well!) ?? [];
  const targetWells = selectedProtocol?.stepDefinitions
    .filter((s) => s.target_well)
    .map((s) => s.target_well!) ?? [];

  const handleCreateRun = () => {
    if (!selectedProtocolId) return;
    createRun.mutate(
      {
        protocol_id: selectedProtocolId,
        operator,
        assigned_device_id: deviceId ? parseInt(deviceId, 10) : null,
      },
      {
        onSuccess: (run) => {
          setCreatedRunId(run.id);
          addNotification("success", `Run #${run.id} created`);
        },
      },
    );
  };

  const handleAssignPlates = () => {
    if (!createdRunId) return;
    assignPlates.mutate(
      {
        runId: createdRunId,
        body: {
          plate_assignments: assignments.map((a) => ({
            ...a,
            template_id: 1,
          })),
          position_mapping: positionMapping,
        },
      },
      {
        onSuccess: () =>
          addNotification("success", "Plates assigned to run"),
      },
    );
  };

  const handleAssignDevice = () => {
    if (!createdRunId || !deviceId) return;
    assignDevice.mutate(
      {
        runId: createdRunId,
        body: { device_id: parseInt(deviceId, 10) },
      },
      {
        onSuccess: () =>
          addNotification("success", "Device assigned to run"),
      },
    );
  };

  if (isLoadingProtocols) {
    return <div className="text-gray-500">Loading protocols…</div>;
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Run Setup</h2>

      {/* Step 1: Select protocol */}
      <div className="rounded-lg border border-gray-200 bg-white p-4 space-y-3">
        <h3 className="text-sm font-semibold text-gray-700">
          1. Select Protocol
        </h3>
        <div className="grid grid-cols-3 gap-4">
          <label className="block col-span-2">
            <span className="text-xs text-gray-500">Protocol</span>
            <select
              value={selectedProtocolId ?? ""}
              onChange={(e) =>
                setSelectedProtocolId(
                  e.target.value ? parseInt(e.target.value, 10) : null,
                )
              }
              className="mt-0.5 block w-full rounded border border-gray-300 px-3 py-2 text-sm"
            >
              <option value="">— select protocol —</option>
              {protocols?.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} (v{p.version}) — {p.approvalState}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="text-xs text-gray-500">Operator</span>
            <input
              type="text"
              value={operator}
              onChange={(e) => setOperator(e.target.value)}
              placeholder="Name"
              className="mt-0.5 block w-full rounded border border-gray-300 px-3 py-2 text-sm"
            />
          </label>
        </div>
        <label className="block w-48">
          <span className="text-xs text-gray-500">Device ID</span>
          <input
            type="number"
            value={deviceId}
            onChange={(e) => setDeviceId(e.target.value)}
            placeholder="Device ID"
            className="mt-0.5 block w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
        </label>
      </div>

      {/* Step 2: Plate assignments + deck mapping */}
      <div className="rounded-lg border border-gray-200 bg-white p-4 space-y-4">
        <h3 className="text-sm font-semibold text-gray-700">
          2. Assign Plates & Deck Positions
        </h3>
        <PlateAssignmentPanel
          assignments={assignments}
          onChange={setAssignments}
        />
        {assignments.length > 0 && (
          <DeckPositionMapper
            assignments={assignments}
            positionMapping={positionMapping}
            onChange={setPositionMapping}
          />
        )}
      </div>

      {/* Step 3: Transfer mapping preview */}
      {selectedProtocol && (sourceWells.length > 0 || targetWells.length > 0) && (
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h3 className="mb-3 text-sm font-semibold text-gray-700">
            3. Transfer Preview
          </h3>
          <WellMappingView
            sourceWells={sourceWells}
            targetWells={targetWells}
            format={
              selectedProtocol.supportedPlateFormats.includes("384")
                ? "384"
                : "96"
            }
          />
        </div>
      )}

      {/* Actions */}
      <div className="flex gap-3">
        {!createdRunId ? (
          <button
            onClick={handleCreateRun}
            disabled={!selectedProtocolId || createRun.isPending}
            className="rounded-md bg-lab-600 px-4 py-2 text-sm font-medium text-white hover:bg-lab-700 disabled:opacity-50"
          >
            {createRun.isPending ? "Creating…" : "Create Run"}
          </button>
        ) : (
          <>
            <button
              onClick={handleAssignPlates}
              disabled={assignments.length === 0 || assignPlates.isPending}
              className="rounded-md bg-lab-600 px-4 py-2 text-sm font-medium text-white hover:bg-lab-700 disabled:opacity-50"
            >
              Save Plate Assignments
            </button>
            <button
              onClick={handleAssignDevice}
              disabled={!deviceId || assignDevice.isPending}
              className="rounded-md border border-lab-600 px-4 py-2 text-sm font-medium text-lab-600 hover:bg-lab-50 disabled:opacity-50"
            >
              Assign Device
            </button>
            <span className="flex items-center text-sm text-green-600">
              Run #{createdRunId} created
            </span>
          </>
        )}
      </div>
    </div>
  );
}
