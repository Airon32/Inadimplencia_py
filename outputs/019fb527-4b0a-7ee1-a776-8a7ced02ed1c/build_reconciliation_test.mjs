import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const outputPath = path.join(
  scriptDir,
  "BI_TESTE_CONCILIACAO_COMPLETA_NOVOS_PEDIDOS.xlsx",
);

const colors = {
  navy: "#0B1F3A",
  blue: "#246BFD",
  blueSoft: "#EAF1FF",
  green: "#0F9D75",
  greenSoft: "#E8F7F2",
  amber: "#D98200",
  amberSoft: "#FFF4D6",
  red: "#C9363E",
  redSoft: "#FDEBEC",
  purple: "#7048E8",
  purpleSoft: "#F0EBFF",
  ink: "#172033",
  muted: "#667085",
  line: "#D8E0EA",
  surface: "#F6F8FB",
  white: "#FFFFFF",
};

const workbook = Workbook.create();
const dataSheet = workbook.worksheets.add("RELATORIO_BI");
const summarySheet = workbook.worksheets.add("RESUMO_TESTE");
const scenariosSheet = workbook.worksheets.add("CENARIOS_ESPERADOS");
const guideSheet = workbook.worksheets.add("LEIA_ME");

const biRows = [
  ["VIVO", "ACME CORP LTDA", "12.345.678/0001-90", "558891", "PED-9011", "1/3", 1250.00, "2026-04-15", "MATCH EXATO", "EM ABERTO", "REG-000101", "Todos os campos de conciliação coincidem."],
  ["TELEFONICA BRASIL", "GLOBEX BRASIL", "98.765.432/0001-10", "558892", "PED-9012", "2/3", 3400.50, "2026-05-10", "MATCH EXATO", "EM ABERTO", "REG-000102", "Todos os campos de conciliação coincidem."],
  ["TIM", "INDUCON SA", "45.123.789/0001-55", "558893", "PED-NOVO-2026-001", "1/1", 890.00, "2026-02-20", "PEDIDO ALTERADO", "EM ABERTO (PROVÁVEL)", "REG-000103", "Pedido é novo; NF, valor, cliente, parcela e operadora coincidem."],
  ["EQUATORIAL ENERGIA", "TECHSOLUTIONS S.A.", "33.444.555/0001-22", "558894", "PED-9014", "1/2", 14900.00, "2026-03-15", "VALOR DIVERGENTE", "DIVERGENTE", "REG-000104", "Valor do BI está R$ 100,00 abaixo da BASE."],
  ["CLARO S.A.", "VAREJO CENTRAL LTDA", "66.777.888/0001-33", "558895", "PED-9015", "2/2", 4500.04, "2026-06-01", "TOLERÂNCIA DE VALOR", "EM ABERTO", "REG-000105", "Diferença de R$ 0,04, dentro da tolerância de R$ 0,05."],
  ["OI", "CLIENTE LABORATORIO X", "00.000.006/0001-00", "558896", "PED-ISOLADO-X", "7/7", 7777.77, "2026-07-31", "SOMENTE NF COINCIDE", "REVISAR", "REG-000106", "Somente a NF coincide; linha não é consumida pelo motor."],
  ["TIM", "LOGISTICA BRASIL ME", "55.666.777/0001-88", "558897", "PED-9017", "1/1", 780.00, "2026-05-18", "MATCH EXATO", "EM ABERTO", "REG-000107", "Todos os campos de conciliação coincidem."],
  ["CLARO S.A.", "ALIMENTOS BRASIL S.A.", "77.888.999/0001-11", "558899", "PED-9019", "2/3", 6200.00, "2026-03-28", "MATCH EXATO", "EM ABERTO", "REG-000109", "Todos os campos de conciliação coincidem."],
  ["TELEFONICA BRASIL", "FARMACIA CENTRAL", "22.333.444/0001-66", "559000", "PED-9020", "1/2", 3100.00, "2026-06-15", "MATCH EXATO", "EM ABERTO", "REG-000110", "Todos os campos de conciliação coincidem."],
  ["ALGAR", "CLIENTE ALFA TESTE LTDA", "10.000.001/0001-00", "700001", "PED-NOVO-7001", "4/7", 987.65, "2026-08-12", "NOVO PEDIDO SEM BASE", "BI NÃO CONSUMIDO", "", "Pedido fictício presente somente no relatório do BI."],
  ["OI", "CLIENTE BETA TESTE LTDA", "10.000.002/0001-00", "700002", "PED-NOVO-7002", "5/8", 1876.54, "2026-08-19", "NOVO PEDIDO SEM BASE", "BI NÃO CONSUMIDO", "", "Pedido fictício presente somente no relatório do BI."],
  ["STARLINK", "CLIENTE GAMA TESTE LTDA", "10.000.003/0001-00", "700003", "PED-NOVO-7003", "6/9", 2765.43, "2026-08-26", "NOVO PEDIDO SEM BASE", "BI NÃO CONSUMIDO", "", "Pedido fictício presente somente no relatório do BI."],
];

const headers = [
  "OPERADORA",
  "CLIENTE",
  "CNPJ",
  "NF",
  "PEDIDO",
  "PARCELA",
  "VALOR_ABERTO",
  "VENCIMENTO",
  "CENARIO_TESTE",
  "RESULTADO_ESPERADO",
  "REGISTRO_BASE",
  "OBSERVACAO",
];

dataSheet.showGridLines = false;
dataSheet.getRange("A1:L13").values = [headers, ...biRows];
dataSheet.getRange("A1:L1").format = {
  fill: colors.navy,
  font: { bold: true, color: colors.white, size: 10 },
  rowHeight: 34,
  verticalAlignment: "center",
  horizontalAlignment: "center",
};
dataSheet.getRange("A2:L13").format = {
  font: { color: colors.ink, size: 10 },
  rowHeight: 32,
  verticalAlignment: "center",
  borders: { insideHorizontal: { style: "thin", color: colors.line } },
};
dataSheet.getRange("G2:G13").format.numberFormat = 'R$ #,##0.00';
dataSheet.getRange("A2:H13").format.wrapText = false;
dataSheet.getRange("I2:L13").format.wrapText = true;
dataSheet.getRange("A:A").format.columnWidth = 23;
dataSheet.getRange("B:B").format.columnWidth = 31;
dataSheet.getRange("C:C").format.columnWidth = 23;
dataSheet.getRange("D:D").format.columnWidth = 13;
dataSheet.getRange("E:E").format.columnWidth = 23;
dataSheet.getRange("F:F").format.columnWidth = 11;
dataSheet.getRange("G:G").format.columnWidth = 18;
dataSheet.getRange("H:H").format.columnWidth = 15;
dataSheet.getRange("I:I").format.columnWidth = 27;
dataSheet.getRange("J:J").format.columnWidth = 25;
dataSheet.getRange("K:K").format.columnWidth = 18;
dataSheet.getRange("L:L").format.columnWidth = 46;
dataSheet.freezePanes.freezeRows(1);
dataSheet.freezePanes.freezeColumns(2);
const dataTable = dataSheet.tables.add("A1:L13", true, "DadosConciliacaoCompleta");
dataTable.style = "TableStyleMedium2";
dataTable.showFilterButton = true;

const expectedStyles = {
  "EM ABERTO": { fill: colors.greenSoft, font: { bold: true, color: colors.green } },
  "EM ABERTO (PROVÁVEL)": { fill: colors.blueSoft, font: { bold: true, color: colors.blue } },
  DIVERGENTE: { fill: colors.redSoft, font: { bold: true, color: colors.red } },
  REVISAR: { fill: colors.amberSoft, font: { bold: true, color: colors.amber } },
  "BI NÃO CONSUMIDO": { fill: colors.purpleSoft, font: { bold: true, color: colors.purple } },
};
biRows.forEach((row, index) => {
  dataSheet.getRange(`J${index + 2}`).format = expectedStyles[row[9]];
});

summarySheet.showGridLines = false;
summarySheet.getRange("A1:H2").merge();
summarySheet.getRange("A1").values = [["TESTE COMPLETO DE CONCILIAÇÃO FINANCEIRA"]];
summarySheet.getRange("A1:H2").format = {
  fill: colors.navy,
  font: { bold: true, color: colors.white, size: 19 },
  verticalAlignment: "center",
  horizontalAlignment: "left",
};
summarySheet.getRange("A3:H3").merge();
summarySheet.getRange("A3").values = [["Carteira sintética criada para validar correspondências, exceções e novos pedidos — não usar em produção."]];
summarySheet.getRange("A3:H3").format = {
  fill: colors.blueSoft,
  font: { color: colors.blue, italic: true, size: 10 },
  rowHeight: 28,
  verticalAlignment: "center",
};

summarySheet.getRange("A5:H6").values = [
  ["LINHAS NO BI", null, "VALOR TOTAL DO ARQUIVO (R$)", null, "PEDIDOS TOTALMENTE NOVOS", null, "BASE ANALISADA", null],
  [null, null, null, null, null, null, 10, null],
];
summarySheet.getRange("A6").formulas = [["=COUNTA(RELATORIO_BI!A2:A13)"]];
summarySheet.getRange("C6").formulas = [["=SUM(RELATORIO_BI!G2:G13)"]];
summarySheet.getRange("E6").formulas = [["=COUNTIF(RELATORIO_BI!I2:I13,\"NOVO PEDIDO SEM BASE\")"]];
for (const column of ["A", "C", "E", "G"]) {
  summarySheet.getRange(`${column}5:${column}6`).format = {
    fill: colors.surface,
    font: { color: colors.muted, bold: true },
    borders: {
      top: { style: "thin", color: colors.line },
      bottom: { style: "thin", color: colors.line },
      left: { style: "thin", color: colors.line },
      right: { style: "thin", color: colors.line },
    },
    verticalAlignment: "center",
  };
  summarySheet.getRange(`${column}6`).format = {
    fill: colors.white,
    font: { color: colors.ink, bold: true, size: 18 },
    borders: {
      bottom: { style: "thin", color: colors.line },
      left: { style: "thin", color: colors.line },
      right: { style: "thin", color: colors.line },
    },
  };
}
summarySheet.getRange("C6").format.numberFormat = 'R$ #,##0.00';
summarySheet.getRange("A5:H6").format.rowHeight = 29;

summarySheet.getRange("A8:H8").merge();
summarySheet.getRange("A8").values = [["RESULTADO ESPERADO AO EXECUTAR A SIMULAÇÃO"]];
summarySheet.getRange("A8:H8").format = {
  fill: colors.blue,
  font: { bold: true, color: colors.white, size: 11 },
  rowHeight: 28,
  verticalAlignment: "center",
};
summarySheet.getRange("A9:C15").values = [
  ["CLASSIFICAÇÃO", "QUANTIDADE", "REGRA VALIDADA"],
  ["EM ABERTO (inclui provável)", null, "Correspondência forte ou provável"],
  ["DIVERGENTE", null, "Valor financeiro acima da tolerância"],
  ["REVISAR", null, "Baixa confiança; somente NF coincidente"],
  ["SEM BI", null, "Registro da BASE omitido no relatório"],
  ["BI NÃO CONSUMIDO", null, "3 pedidos novos + 1 linha para revisão"],
  ["TAXA DE CONCILIAÇÃO", null, "Em aberto ÷ total da BASE"],
];
summarySheet.getRange("B10").formulas = [["=COUNTIF(RELATORIO_BI!J2:J13,\"EM ABERTO\")+COUNTIF(RELATORIO_BI!J2:J13,\"EM ABERTO (PROVÁVEL)\")"]];
summarySheet.getRange("B11").formulas = [["=COUNTIF(RELATORIO_BI!J2:J13,\"DIVERGENTE\")"]];
summarySheet.getRange("B12").formulas = [["=COUNTIF(RELATORIO_BI!J2:J13,\"REVISAR\")"]];
summarySheet.getRange("B13").formulas = [["=COUNTIF(CENARIOS_ESPERADOS!G2:G12,\"SEM BI\")"]];
summarySheet.getRange("B14").formulas = [["=COUNTIF(RELATORIO_BI!J2:J13,\"BI NÃO CONSUMIDO\")+COUNTIF(RELATORIO_BI!J2:J13,\"REVISAR\")"]];
summarySheet.getRange("B15").formulas = [["=B10/10"]];
summarySheet.getRange("B15").format.numberFormat = "0%";
summarySheet.getRange("A9:C9").format = {
  fill: colors.navy,
  font: { bold: true, color: colors.white },
  rowHeight: 27,
};
summarySheet.getRange("A10:C15").format = {
  font: { color: colors.ink },
  rowHeight: 27,
  verticalAlignment: "center",
  borders: { insideHorizontal: { style: "thin", color: colors.line } },
};
summarySheet.getRange("B10:B15").format = {
  font: { bold: true, color: colors.blue, size: 12 },
  horizontalAlignment: "center",
};

summarySheet.getRange("E9:H9").merge();
summarySheet.getRange("E9").values = [["CHECKLIST DE ACEITE"]];
summarySheet.getRange("E9:H9").format = {
  fill: colors.navy,
  font: { bold: true, color: colors.white },
  rowHeight: 27,
};
summarySheet.getRange("E10:H15").merge();
summarySheet.getRange("E10").values = [[
  "1. O painel deve mostrar 7 em aberto, 1 divergente, 1 sem BI e 1 revisar.\n\n" +
  "2. A NF 558893 deve aparecer como provável.\n\n" +
  "3. A NF 558895 deve aceitar a diferença de R$ 0,04.\n\n" +
  "4. O resumo técnico deve registrar 4 linhas do BI não consumidas.\n\n" +
  "5. Não aprove o lote se o objetivo for somente testar."
]];
summarySheet.getRange("E10:H15").format = {
  fill: colors.surface,
  font: { color: colors.ink, size: 10 },
  wrapText: true,
  verticalAlignment: "top",
  borders: {
    bottom: { style: "thin", color: colors.line },
    left: { style: "thin", color: colors.line },
    right: { style: "thin", color: colors.line },
  },
};

summarySheet.getRange("A17:H17").merge();
summarySheet.getRange("A17").values = [["Observação importante: o motor atual contabiliza pedidos que existem somente no BI como ‘BI não consumido’; eles ainda não aparecem como linhas individuais no painel."]];
summarySheet.getRange("A17:H17").format = {
  fill: colors.amberSoft,
  font: { bold: true, color: colors.amber, size: 10 },
  rowHeight: 34,
  wrapText: true,
  verticalAlignment: "center",
};
summarySheet.getRange("A:A").format.columnWidth = 32;
summarySheet.getRange("B:B").format.columnWidth = 16;
summarySheet.getRange("C:C").format.columnWidth = 40;
summarySheet.getRange("D:D").format.columnWidth = 4;
summarySheet.getRange("E:E").format.columnWidth = 25;
summarySheet.getRange("F:F").format.columnWidth = 16;
summarySheet.getRange("G:G").format.columnWidth = 23;
summarySheet.getRange("H:H").format.columnWidth = 16;
summarySheet.freezePanes.freezeRows(3);

const scenarioHeaders = ["ID", "LINHA BI", "REGISTRO BASE", "TIPO DE TESTE", "EVIDÊNCIA PRINCIPAL", "PONTOS", "SAÍDA ESPERADA", "O QUE CONFERIR"];
const scenarioRows = [
  ["T01", 2, "REG-000101", "Match exato", "Todos os campos", 100, "EM ABERTO", "NF 558891 conciliada sem ressalvas"],
  ["T02", 3, "REG-000102", "Match exato", "Todos os campos", 100, "EM ABERTO", "NF 558892 conciliada sem ressalvas"],
  ["T03", 4, "REG-000103", "Pedido alterado", "NF + valor + cliente + parcela + operadora", 75, "EM ABERTO (PROVÁVEL)", "Pedido novo PED-NOVO-2026-001"],
  ["T04", 5, "REG-000104", "Divergência financeira", "NF + pedido + cliente + parcela + operadora", 85, "DIVERGENTE", "Diferença de R$ 100,00"],
  ["T05", 6, "REG-000105", "Tolerância financeira", "Diferença de apenas R$ 0,04", 100, "EM ABERTO", "Tolerância máxima de R$ 0,05"],
  ["T06", 7, "REG-000106", "Baixa confiança", "Somente NF", 40, "REVISAR", "A linha permanece não consumida"],
  ["T07", 8, "REG-000107", "Match exato", "Todos os campos", 100, "EM ABERTO", "NF 558897 conciliada sem ressalvas"],
  ["T08", null, "REG-000108", "Ausente do BI", "Nenhuma", 0, "SEM BI", "NF 558898 não consta na planilha"],
  ["T09", 9, "REG-000109", "Match exato", "Todos os campos", 100, "EM ABERTO", "NF 558899 conciliada sem ressalvas"],
  ["T10", 10, "REG-000110", "Match exato", "Todos os campos", 100, "EM ABERTO", "NF 559000 conciliada sem ressalvas"],
  ["T11–T13", "11–13", "SEM BASE", "Pedidos novos", "Sem correspondência na BASE", 0, "BI NÃO CONSUMIDO", "PED-NOVO-7001, 7002 e 7003"],
];

scenariosSheet.showGridLines = false;
scenariosSheet.getRange("A1:H12").values = [scenarioHeaders, ...scenarioRows];
scenariosSheet.getRange("A1:H1").format = {
  fill: colors.navy,
  font: { bold: true, color: colors.white, size: 10 },
  rowHeight: 34,
  verticalAlignment: "center",
};
scenariosSheet.getRange("A2:H12").format = {
  font: { color: colors.ink, size: 10 },
  rowHeight: 34,
  verticalAlignment: "center",
  wrapText: true,
  borders: { insideHorizontal: { style: "thin", color: colors.line } },
};
scenariosSheet.getRange("F2:F12").format = {
  font: { bold: true, color: colors.blue },
  horizontalAlignment: "center",
};
scenariosSheet.getRange("B2:C12").format.horizontalAlignment = "center";
scenariosSheet.getRange("G2:G12").format = {
  font: { bold: true, color: colors.ink },
};
scenariosSheet.getRange("A:A").format.columnWidth = 13;
scenariosSheet.getRange("B:B").format.columnWidth = 12;
scenariosSheet.getRange("C:C").format.columnWidth = 18;
scenariosSheet.getRange("D:D").format.columnWidth = 27;
scenariosSheet.getRange("E:E").format.columnWidth = 39;
scenariosSheet.getRange("F:F").format.columnWidth = 11;
scenariosSheet.getRange("G:G").format.columnWidth = 26;
scenariosSheet.getRange("H:H").format.columnWidth = 40;
scenariosSheet.freezePanes.freezeRows(1);
const scenariosTable = scenariosSheet.tables.add("A1:H12", true, "MatrizCenariosEsperados");
scenariosTable.style = "TableStyleMedium2";
scenariosTable.showFilterButton = true;

guideSheet.showGridLines = false;
guideSheet.getRange("A1:H2").merge();
guideSheet.getRange("A1").values = [["COMO EXECUTAR O TESTE"]];
guideSheet.getRange("A1:H2").format = {
  fill: colors.navy,
  font: { bold: true, color: colors.white, size: 19 },
  verticalAlignment: "center",
};
guideSheet.getRange("A3:H3").merge();
guideSheet.getRange("A3").values = [["Arquivo preparado em 01/08/2026 • Dados 100% fictícios • Compatível com o motor atual do Scan Control"]];
guideSheet.getRange("A3:H3").format = {
  fill: colors.blueSoft,
  font: { color: colors.blue, italic: true, size: 10 },
  rowHeight: 27,
};
guideSheet.getRange("A5:B11").values = [
  ["PASSO", "AÇÃO"],
  [1, "Abra o menu Conciliação Financeira."],
  [2, "Selecione este arquivo na área Relatório do BI Financeiro."],
  [3, "Clique em Executar Simulação."],
  [4, "Compare os quatro indicadores com a aba RESUMO_TESTE."],
  [5, "Filtre a fila por NF e confira as evidências descritas em CENARIOS_ESPERADOS."],
  [6, "Se o objetivo for somente validar o sistema, não clique em Aprovar lote."],
];
guideSheet.getRange("A5:B5").format = {
  fill: colors.blue,
  font: { bold: true, color: colors.white },
  rowHeight: 27,
};
guideSheet.getRange("A6:B11").format = {
  font: { color: colors.ink, size: 10 },
  rowHeight: 31,
  verticalAlignment: "center",
  wrapText: true,
  borders: { insideHorizontal: { style: "thin", color: colors.line } },
};
guideSheet.getRange("A6:A11").format = {
  fill: colors.blueSoft,
  font: { bold: true, color: colors.blue, size: 12 },
  horizontalAlignment: "center",
};

guideSheet.getRange("D5:H5").merge();
guideSheet.getRange("D5").values = [["O QUE ESTE ARQUIVO VALIDA"]];
guideSheet.getRange("D5:H5").format = {
  fill: colors.blue,
  font: { bold: true, color: colors.white },
  rowHeight: 27,
};
guideSheet.getRange("D6:H11").values = [
  ["✓", "Match exato", null, null, "Pontuação máxima e conciliação direta"],
  ["✓", "Pedido alterado", null, null, "Correspondência provável sem falso negativo"],
  ["✓", "Valor divergente", null, null, "Exceção financeira acima da tolerância"],
  ["✓", "Revisão manual", null, null, "Baixa confiança sem consumo indevido"],
  ["✓", "Ausência no BI", null, null, "Registro da BASE sem correspondente"],
  ["✓", "Pedidos novos", null, null, "Três linhas totalmente novas no relatório"],
];
guideSheet.getRange("D6:H11").format = {
  font: { color: colors.ink, size: 10 },
  rowHeight: 31,
  verticalAlignment: "center",
  borders: { insideHorizontal: { style: "thin", color: colors.line } },
};
guideSheet.getRange("D6:D11").format = {
  fill: colors.greenSoft,
  font: { bold: true, color: colors.green, size: 12 },
  horizontalAlignment: "center",
};

guideSheet.getRange("A13:H13").merge();
guideSheet.getRange("A13").values = [["SEGURANÇA E GOVERNANÇA DO TESTE"]];
guideSheet.getRange("A13:H13").format = {
  fill: colors.navy,
  font: { bold: true, color: colors.white },
  rowHeight: 27,
};
const governanceNotes = [
  "• Todos os nomes, CNPJs e pedidos novos desta planilha são dados sintéticos para QA.",
  "• O arquivo não contém dados pessoais, senhas, tokens ou credenciais.",
  "• Use a simulação para validar o resultado antes de qualquer aprovação.",
  "• A aprovação altera a BASE; mantenha o teste em modo de simulação se não quiser persistir mudanças.",
];
governanceNotes.forEach((note, index) => {
  const row = 14 + index;
  guideSheet.getRange(`A${row}:H${row}`).merge();
  guideSheet.getRange(`A${row}`).values = [[note]];
});
guideSheet.getRange("A14:H17").format = {
  fill: colors.surface,
  font: { color: colors.ink, size: 10 },
  wrapText: true,
  rowHeight: 29,
  verticalAlignment: "center",
  borders: {
    bottom: { style: "thin", color: colors.line },
    left: { style: "thin", color: colors.line },
    right: { style: "thin", color: colors.line },
  },
};
guideSheet.getRange("A19:H19").merge();
guideSheet.getRange("A19").values = [["ATENÇÃO: a primeira aba RELATORIO_BI está definida como aba ativa porque é ela que o motor lê."]];
guideSheet.getRange("A19:H19").format = {
  fill: colors.amberSoft,
  font: { bold: true, color: colors.amber, size: 10 },
  rowHeight: 30,
  verticalAlignment: "center",
};
guideSheet.getRange("A:A").format.columnWidth = 11;
guideSheet.getRange("B:B").format.columnWidth = 55;
guideSheet.getRange("C:C").format.columnWidth = 4;
guideSheet.getRange("D:D").format.columnWidth = 8;
guideSheet.getRange("E:E").format.columnWidth = 25;
guideSheet.getRange("F:F").format.columnWidth = 4;
guideSheet.getRange("G:G").format.columnWidth = 4;
guideSheet.getRange("H:H").format.columnWidth = 42;

workbook.worksheets.setActiveWorksheet("RELATORIO_BI");
workbook.recalculate();

const previewRanges = {
  RELATORIO_BI: "A1:L13",
  RESUMO_TESTE: "A1:H17",
  CENARIOS_ESPERADOS: "A1:H12",
  LEIA_ME: "A1:H19",
};

for (const [sheetName, range] of Object.entries(previewRanges)) {
  const preview = await workbook.render({ sheetName, range, scale: 1.25, format: "png" });
  await fs.writeFile(
    path.join(scriptDir, `preview_${sheetName.toLowerCase()}.png`),
    Buffer.from(await preview.arrayBuffer()),
  );
}

for (const [sheetName, range] of Object.entries(previewRanges)) {
  const inspection = await workbook.inspect({
    kind: "table",
    range: `${sheetName}!${range}`,
    include: "values,formulas",
    tableMaxRows: 24,
    tableMaxCols: 14,
    maxChars: 12000,
  });
  console.log(`INSPECTION_${sheetName}`);
  console.log(inspection.ndjson);
}

const formulaErrors = await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 100 },
  summary: "final formula error scan",
});
console.log("FORMULA_ERROR_SCAN");
console.log(formulaErrors.ndjson);

const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(outputPath);
console.log(`OUTPUT=${outputPath}`);
