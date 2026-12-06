const form = document.querySelector("#extract-form");
const columnOptions = document.querySelector("#column-options");
const conditions = document.querySelector("#conditions");
const addConditionButton = document.querySelector("#add-condition");
const extractButton = document.querySelector("#extract-button");
const status = document.querySelector("#status");
const results = document.querySelector("#results");
const resultSummary = document.querySelector("#result-summary");
const resultHead = document.querySelector("#result-head");
const resultBody = document.querySelector("#result-body");
const tableContainer = document.querySelector("#table-container");
const emptyResult = document.querySelector("#empty-result");
const downloadButton = document.querySelector("#download-button");

let pythonModule;
let dataframe;
let columns = [];
let numericColumns = new Set();
let extractedCsv = "";

/** Pythonから取得した列名を出力対象チェックボックスとして表示します。 */
function renderColumns() {
  columnOptions.replaceChildren();

  for (const column of columns) {
    const label = document.createElement("label");
    label.className = "column-option";

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.name = "output-column";
    checkbox.value = column;
    checkbox.checked = true;

    const text = document.createElement("span");
    text.textContent = column;

    label.append(checkbox, text);
    columnOptions.append(label);
  }
}

/** 選択列の型に応じて利用可能な比較演算子を設定します。 */
function setOperatorOptions(select, column) {
  const operators = numericColumns.has(column)
    ? ["=", "!=", ">", ">=", "<", "<="]
    : ["=", "!="];
  const currentValue = operators.includes(select.value) ? select.value : "=";

  select.replaceChildren();
  for (const operator of operators) {
    const option = document.createElement("option");
    option.value = operator;
    option.textContent = operator;
    select.append(option);
  }
  select.value = currentValue;
}

/** 抽出条件の入力欄を追加します。 */
function addCondition() {
  const row = document.createElement("div");
  row.className = "condition-row";

  const columnSelect = document.createElement("select");
  columnSelect.className = "condition-column";
  columnSelect.setAttribute("aria-label", "条件の列");
  for (const column of columns) {
    const option = document.createElement("option");
    option.value = column;
    option.textContent = column;
    columnSelect.append(option);
  }

  const operatorSelect = document.createElement("select");
  operatorSelect.className = "condition-operator";
  operatorSelect.setAttribute("aria-label", "比較演算子");
  setOperatorOptions(operatorSelect, columnSelect.value);

  const valueInput = document.createElement("input");
  valueInput.className = "condition-value";
  valueInput.type = numericColumns.has(columnSelect.value) ? "number" : "text";
  valueInput.step = "any";
  valueInput.placeholder = "値を入力";
  valueInput.setAttribute("aria-label", "条件の値");

  /** 選択列に合わせて演算子と入力欄の型を更新します。 */
  function updateConditionInput() {
    setOperatorOptions(operatorSelect, columnSelect.value);
    valueInput.type = numericColumns.has(columnSelect.value)
      ? "number"
      : "text";
    valueInput.value = "";
  }
  columnSelect.addEventListener("change", updateConditionInput);

  const removeButton = document.createElement("button");
  removeButton.className = "remove-condition";
  removeButton.type = "button";
  removeButton.textContent = "削除";
  removeButton.setAttribute("aria-label", "この条件を削除");
  /** この条件行を画面から削除します。 */
  function removeCondition() {
    row.remove();
  }
  removeButton.addEventListener("click", removeCondition);

  row.append(columnSelect, operatorSelect, valueInput, removeButton);
  conditions.append(row);
  valueInput.focus();
}

/** 抽出結果の列見出しと先頭10行をテーブルに表示します。 */
function renderResults(outputColumns, rows) {
  resultHead.replaceChildren();
  resultBody.replaceChildren();
  emptyResult.hidden = rows.length > 0;
  tableContainer.hidden = rows.length === 0;
  document.querySelector(".preview-note").hidden = rows.length === 0;

  if (rows.length === 0) {
    return;
  }

  const headingRow = document.createElement("tr");
  for (const column of outputColumns) {
    const heading = document.createElement("th");
    heading.scope = "col";
    heading.textContent = column;
    headingRow.append(heading);
  }
  resultHead.append(headingRow);

  for (const row of rows.slice(0, 10)) {
    const tableRow = document.createElement("tr");
    for (const column of outputColumns) {
      const cell = document.createElement("td");
      cell.textContent = row[column] ?? "";
      tableRow.append(cell);
    }
    resultBody.append(tableRow);
  }
}

/** 入力された条件と出力列をPythonへ渡し、抽出結果を画面に反映します。 */
async function extractData(event) {
  event.preventDefault();
  status.textContent = "";

  const selectedColumns = [];
  for (const checkbox of document.querySelectorAll(
    'input[name="output-column"]:checked',
  )) {
    selectedColumns.push(checkbox.value);
  }
  if (selectedColumns.length === 0) {
    status.textContent = "出力対象列を1つ以上選択してください。";
    return;
  }

  const conditionsToApply = [];
  for (const conditionRow of conditions.querySelectorAll(".condition-row")) {
    const column = conditionRow.querySelector(".condition-column").value;
    const operator = conditionRow.querySelector(".condition-operator").value;
    const value = conditionRow.querySelector(".condition-value").value.trim();
    if (value === "") {
      status.textContent = "抽出条件の値を入力してください。";
      conditionRow.querySelector(".condition-value").focus();
      return;
    }
    conditionsToApply.push({ column, operator, value });
  }

  extractButton.disabled = true;
  status.textContent = "Pythonで抽出しています…";
  try {
    const result = pythonModule.extract_json(
      dataframe,
      JSON.stringify(conditionsToApply),
      JSON.stringify(selectedColumns),
    );
    const resultJson = typeof result === "string" ? result : result.toJs();
    if (typeof result !== "string") {
      result.destroy();
    }
    const output = JSON.parse(resultJson);

    extractedCsv = output.csv;
    resultSummary.textContent = `${output.count}件を抽出（全${output.total}件）`;
    renderResults(output.columns, output.rows);
    results.hidden = false;
    results.scrollIntoView({ behavior: "smooth", block: "start" });
    status.textContent = "";
  } catch (error) {
    status.textContent = `抽出に失敗しました: ${error.message}`;
  } finally {
    extractButton.disabled = false;
  }
}

/** Pythonが生成したCSVをUTF-8ファイルとしてダウンロードします。 */
function downloadCsv() {
  const blob = new Blob(["\ufeff", extractedCsv], {
    type: "text/csv;charset=utf-8",
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "extracted-data.csv";
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(revokeDownloadUrl.bind(null, url), 1000);
}

/** ダウンロード後に一時URLを解放します。 */
function revokeDownloadUrl(url) {
  URL.revokeObjectURL(url);
}

/** Pyodide、Pythonモジュール、CSVを初期化して画面操作を有効にします。 */
async function initialize() {
  try {
    status.textContent = "Python環境とCSVを読み込んでいます…";
    const [pythonResponse, csvResponse] = await Promise.all([
      fetch("./src/extractor.py"),
      fetch("./data/iris.csv"),
    ]);
    if (!pythonResponse.ok || !csvResponse.ok) {
      throw new Error("PythonファイルまたはCSVを読み込めませんでした。");
    }

    const [pythonSource, csvText] = await Promise.all([
      pythonResponse.text(),
      csvResponse.text(),
    ]);

    const pyodide = await loadPyodide();
    await pyodide.loadPackage("pandas");
    pyodide.FS.writeFile("/extractor.py", pythonSource);
    await pyodide.runPythonAsync(
      "import sys\nsys.path.insert(0, '/')\nimport extractor",
    );
    pythonModule = pyodide.pyimport("extractor");
    dataframe = pythonModule.load_data(csvText);

    const pythonColumns = pythonModule.COLUMNS;
    columns = pythonColumns.toJs();
    pythonColumns.destroy();

    const pythonNumericColumns = pythonModule.NUMERIC_COLUMNS;
    numericColumns = new Set(pythonNumericColumns.toJs());
    pythonNumericColumns.destroy();

    renderColumns();
    addConditionButton.disabled = false;
    extractButton.disabled = false;
    status.textContent = "";
  } catch (error) {
    columnOptions.replaceChildren();
    status.textContent = `初期化に失敗しました: ${error.message}`;
  }
}

form.addEventListener("submit", extractData);
addConditionButton.addEventListener("click", addCondition);
downloadButton.addEventListener("click", downloadCsv);
initialize();
