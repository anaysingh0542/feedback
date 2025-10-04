// src/services/excelParserService.ts
import * as XLSX from 'xlsx';

/**
 * Reads an .xlsx file from the given file path and converts it to an array of JSON objects.
 * @param filePath The path to the .xlsx file.
 * @returns An array of objects, where each object represents a row.
 */
export function parseExcelFile(filePath: string): any[] {
  try {
    console.log(`Reading and parsing Excel file from: ${filePath}`);
    const workbook = XLSX.readFile(filePath);
    const sheetName = workbook.SheetNames[0] ?? '';
    const worksheet = sheetName ? workbook.Sheets[sheetName] : undefined;
    if (!worksheet) {
      console.warn('No worksheet found in Excel file.');
      return [];
    }
    const jsonData = XLSX.utils.sheet_to_json(worksheet);
    console.log(`Successfully parsed ${jsonData.length} records from the Excel file.`);
    return jsonData;
  } catch (error) {
    console.error(`CRITICAL: Failed to parse Excel file at ${filePath}`, error);
    throw new Error('Could not parse Excel file.');
  }
}
