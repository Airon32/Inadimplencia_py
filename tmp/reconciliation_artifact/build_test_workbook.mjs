import fs from "node:fs/promises";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const outputDir = "C:/Users/Airon/Documents/Inadimplencia_py/outputs/reconciliation_test";
await fs.mkdir(outputDir, { recursive: true });

const workbook = Workbook.create();
const dataSheet = workbook.worksheets.add("RELATORIO_BI");
const guideSheet = workbook.worksheets.add("LEIA-ME");

dataSheet.showGridLines = false;
dataSheet.getRange("A1:I8").values = [
  ["OPERADORA", "CLIENTE", "CNPJ", "NF", "PEDIDO", "PARCELA", "VALOR_ABERTO", "VENCIMENTO", "CENARIO_TESTE"],
  ["NEXA TELECOM", "ACME CORP LTDA", "12.345.678/0001-90", "558891", "PED-9011", "1/3", 1250, "2026-04-15", "MATCH FORTE - dados iguais à BASE"],
  ["TELECOM CORP", "GLOBEX BRASIL", "98.765.432/0001-10", "558892", "PED-9012", "2/3", 3999.9, "2026-05-10", "DIVERGENTE - valor propositalmente alterado"],
  ["OPERADORA TESTE", "CLIENTE DIFERENTE", "00.000.000/0000-00", "558893", "PED-X999", "9/9", 7777, "2026-12-31", "REVISAR - somente a NF coincide"],
  ["DELTA ENERGIA", "TECHSOLUTIONS S.A.", "33.444.555/0001-22", "558894", "PED-9014", "1/2", 14200, "2026-03-15", "MATCH FORTE - dados iguais à BASE"],
  ["OMEGA TELECOM S.A.", "VAREJO CENTRAL LTDA", "66.777.888/0001-33", "558895", "PED-9015", "2/2", 4500, "2026-06-01", "MATCH FORTE - dados iguais à BASE"],
  ["VERTEX TELECOM", "CLIENTE NOVO TESTE", "10.000.000/0001-10", "999001", "PED-NOVO", "1/1", 980, "2026-07-20", "SOMENTE NO BI - não existe na BASE"],
  ["NEXA TELECOM", "SERVICOS EXPRESS S.A.", "11.222.333/0001-44", "558896", "PED-9016", "3/3", 2300, "2026-04-01", "MATCH FORTE - dados iguais à BASE"],
];

const header = dataSheet.getRange("A1:I1");
header.format = {
  fill: "#142B4A",
  font: { bold: true, color: "#FFFFFF" },
  rowHeight: 30,
  verticalAlignment: "center",
};
dataSheet.getRange("A2:I8").format = {
  font: { color: "#182335" },
  rowHeight: 25,
  verticalAlignment: "center",
  borders: { insideHorizontal: { style: "thin", color: "#E4E9F0" } },
};
dataSheet.getRange("G2:G8").format.numberFormat = 'R$ #,##0.00';
dataSheet.getRange("A1:I8").format.wrapText = false;
dataSheet.getRange("A:A").format.columnWidth = 21;
dataSheet.getRange("B:B").format.columnWidth = 27;
dataSheet.getRange("C:C").format.columnWidth = 24;
dataSheet.getRange("D:D").format.columnWidth = 13;
dataSheet.getRange("E:E").format.columnWidth = 16;
dataSheet.getRange("F:F").format.columnWidth = 12;
dataSheet.getRange("G:G").format.columnWidth = 17;
dataSheet.getRange("H:H").format.columnWidth = 16;
dataSheet.getRange("I:I").format.columnWidth = 43;
dataSheet.freezePanes.freezeRows(1);
const dataTable = dataSheet.tables.add("A1:I8", true, "ReconciliationTestData");
dataTable.style = "TableStyleMedium2";
dataTable.showFilterButton = true;

guideSheet.showGridLines = false;
guideSheet.getRange("A1:F1").merge();
guideSheet.getRange("A1").values = [["GUIA DO TESTE DE CONCILIAÇÃO"]];
guideSheet.getRange("A1:F1").format = { fill: "#142B4A", font: { bold: true, color: "#FFFFFF", size: 16 }, rowHeight: 38, verticalAlignment: "center" };
guideSheet.getRange("A3:B9").values = [
  ["Passo", "O que fazer"],
  [1, "Abra a tela Conciliação no Scan Control."],
  [2, "Selecione este arquivo na área Relatório do BI Financeiro."],
  [3, "Clique em Executar Simulação."],
  [4, "Confira as classificações e evidências. Não aprove o lote se quiser apenas testar."],
  [5, "MATCH FORTE deve aparecer como EM ABERTO."],
  [6, "O valor alterado deve aparecer como DIVERGENTE; a NF 558893 deve exigir REVISÃO."],
];
guideSheet.getRange("D3:F8").values = [
  ["Cenário", "Resultado esperado", "Finalidade"],
  ["Dados iguais", "EM ABERTO", "Validar match forte"],
  ["Valor alterado", "DIVERGENTE", "Validar diferença financeira"],
  ["Somente NF coincide", "REVISAR", "Validar baixa confiança"],
  ["Linha ausente do BI", "SEM BI", "Validar exceção manual"],
  ["Linha só no BI", "BI não consumido", "Validar sobra do relatório"],
];
guideSheet.getRange("A3:B3").format = { fill: "#246BFD", font: { bold: true, color: "#FFFFFF" } };
guideSheet.getRange("D3:F3").format = { fill: "#246BFD", font: { bold: true, color: "#FFFFFF" } };
guideSheet.getRange("A3:B9").format.borders = { insideHorizontal: { style: "thin", color: "#E4E9F0" } };
guideSheet.getRange("D3:F8").format.borders = { insideHorizontal: { style: "thin", color: "#E4E9F0" } };
guideSheet.getRange("A4:A9").format = { fill: "#EDF3FF", font: { bold: true, color: "#246BFD" }, horizontalAlignment: "center" };
guideSheet.getRange("A:A").format.columnWidth = 10;
guideSheet.getRange("B:B").format.columnWidth = 58;
guideSheet.getRange("C:C").format.columnWidth = 4;
guideSheet.getRange("D:D").format.columnWidth = 25;
guideSheet.getRange("E:E").format.columnWidth = 25;
guideSheet.getRange("F:F").format.columnWidth = 34;
guideSheet.getRange("A3:F9").format.wrapText = true;
guideSheet.getRange("A4:F9").format.rowHeight = 32;

const dataPreview = await workbook.render({ sheetName: "RELATORIO_BI", range: "A1:I8", scale: 1.3, format: "png" });
await fs.writeFile(`${outputDir}/preview_dados.png`, new Uint8Array(await dataPreview.arrayBuffer()));
const guidePreview = await workbook.render({ sheetName: "LEIA-ME", range: "A1:F9", scale: 1.3, format: "png" });
await fs.writeFile(`${outputDir}/preview_guia.png`, new Uint8Array(await guidePreview.arrayBuffer()));

const inspection = await workbook.inspect({ kind: "table", range: "RELATORIO_BI!A1:I8", include: "values,formulas", tableMaxRows: 10, tableMaxCols: 10, maxChars: 5000 });
console.log(inspection.ndjson);
const errors = await workbook.inspect({ kind: "match", searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A", options: { useRegex: true, maxResults: 100 }, summary: "final formula error scan" });
console.log(errors.ndjson);

const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(`${outputDir}/BI_TESTE_CONCILIACAO.xlsx`);
