/**
 * Plate coordinate utilities for well ID conversion and validation.
 * Supports 96-well (A-H, 1-12) and 384-well (A-P, 1-24) formats.
 */

export const WELL_FORMATS: Record<string, { rows: number; columns: number }> = {
  "96": { rows: 8, columns: 12 },
  "384": { rows: 16, columns: 24 },
};

export interface WellCoords {
  row: number;
  column: number;
}

export function rowToLetter(row: number): string {
  if (row < 0 || row > 25) {
    throw new Error(`Row index ${row} is out of range (0-25)`);
  }
  return String.fromCharCode("A".charCodeAt(0) + row);
}

export function letterToRow(letter: string): number {
  if (letter.length !== 1 || !/^[a-zA-Z]$/.test(letter)) {
    throw new Error(`Invalid row letter: "${letter}"`);
  }
  return letter.toUpperCase().charCodeAt(0) - "A".charCodeAt(0);
}

export function coordsToWellId(row: number, column: number): string {
  const letter = rowToLetter(row);
  return `${letter}${String(column + 1).padStart(2, "0")}`;
}

export function wellIdToCoords(wellId: string): WellCoords {
  if (wellId.length < 2 || wellId.length > 3) {
    throw new Error(`Invalid well ID format: "${wellId}"`);
  }
  const row = letterToRow(wellId[0]!);
  const colStr = wellId.slice(1);
  const col1Based = parseInt(colStr, 10);
  if (isNaN(col1Based) || col1Based < 1) {
    throw new Error(`Invalid column in well ID: "${wellId}"`);
  }
  return { row, column: col1Based - 1 };
}

export function isValidWell(wellId: string, formatType: string): boolean {
  const fmt = WELL_FORMATS[formatType];
  if (!fmt) return false;
  try {
    const coords = wellIdToCoords(wellId);
    return (
      coords.row >= 0 &&
      coords.row < fmt.rows &&
      coords.column >= 0 &&
      coords.column < fmt.columns
    );
  } catch {
    return false;
  }
}

export function generateWellGrid(formatType: string): string[] {
  const fmt = WELL_FORMATS[formatType];
  if (!fmt) {
    throw new Error(`Unknown plate format: "${formatType}"`);
  }
  const wells: string[] = [];
  for (let row = 0; row < fmt.rows; row++) {
    for (let col = 0; col < fmt.columns; col++) {
      wells.push(coordsToWellId(row, col));
    }
  }
  return wells;
}
