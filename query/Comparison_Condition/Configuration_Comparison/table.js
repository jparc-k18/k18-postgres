const root = context.element.querySelector(".rc-results");

const rows = context.data;

const container = root.querySelector("#rc-comparison-tables");

const differenceCheckbox = root.querySelector("rc-difference-only");

const categories = [
    {
	key: "MAGNET",
	title: "MAGNET / CSET"
    },
    {
	key: "SLIT",
	title: "SLIT / POSITION"
    },
    {
	key: "ESS",
	title: "ESS / VSET"
    }
];

function createElement(tag, className="",text=""){

    const element = document.createElement(tag);

    element.className = className;
    element.textContent = text;

    return element;
}

function updateSummary() {

    const matched = rows.filter(	
	r => r.row_class === "matched"
    ).length;

    const changed = rows.filter(
	r => r.row_class === "changed"
    ).length;

    const missing = rows.filter(
	r => r.row_class === "missing"
    ).length;

    root.querySelector("#rc-total").textContent = rows.length;
    root.querySelector("#rc-matched").textContent = matched;
    root.querySelector("#rc-chenged").textContent = changed;
    root.querySelector("#rc-missing").textContent = missing;
        
}

function createTable(data, side) {

    const sideClass = side === "a" ? "reference" : "comparison";
    const sideTitle = side === "a" ? "REFERENCE RUN" : "COMPARISON RUN";
    const valueKey = side === "a" ? "value_a" : "value_b";
    const observedKey = side === "a" ? "observed_a" : "observed_b";

    const card = createElement("div", `rc-table-card ${sideClass}`);
    const title = createElement("div",`rc-table-title`,sideTitle);

    card.appendChild(title);

    const table = createElement("table","rc-table");

    const thead = document.createElement("thead");

    const headerRow = document.createElement("tr");

    for(const label of ["Group", "Parameter", "Value"]){
	
	const th = createElement(
	    "th","",label
	);

	headerRow.appendChild(th);
    }

    thead.appendChild(headerRow);
    table.appendChild(thead);

    const tbody = document.createElement("tbody");

    for(const row of data){

	const tr = createElement("tr",row.row_class);
	const group = createElement("td","",row.group_name);
	const parameter = createElement("td","",row.parameter);
	const value = createElement("td","rc-value",row[valueKey] ?? "N/A");
	value.title = row[observedKey] ? `Observed: ${row[observedKey]} JST`: "No observation";

	tr.appendChild(group);
	tr.appendChild(parameter);
	tr.appendChild(value);
	
	tbody.appendChild(tr);
    }

    if (data.length === 0) {
	const tr = document.createElement("tr");

	const td = createElement("td","rc-empty","No parameters to display");

	td.colSpan = 3;

	tr.appendChild(td);
	tbody.appendChild(tr);
    }

    table.appendChild(tbody);
    card.appendChild(table);

    return card;
}

function createCategory(category) {

    const allRows = rows.filter(
	r => r.category === category.key
    );

    const changedCount = allRows.filter(
	r => r.row_class ==- "changed"
    ).length;

    const missingCount = allRows.filter(
	r => r.row_class === "missing"
    ).length;

    const visibleRows = differenceCheckbox.checked
	  ? allRows.filter(
	      r => r.row_class === "changed"
	  ) : allRows;

    const section = createElement("div", "rc-category");
    const heading = createElement("div", "rc-category-title",category.title);
    const count = createElement("div","rc-category-count",`${changedCount} changed / ` + `${missingCount} missing`);

    heading.appendChild(title);
    heading.appendChild(count);

    section.appendChild(heading);

    const grid = createElement("div","rc-table-grid");

    grid.appendChild(createTable(visibleRows, "a"));
    grid.appendChild(createTable(visibleRows, "b"));

    section.appendChild(grid);

    return section;
}

function renderTables() {

    container.replaceChildren();

    for(const category of categories){

	container.replaceChildren();

	for(const category of categories){
	    container.appendChild(createCategory(category));
	}
    }    
}

differenceCheckbox.onchange = () =>{
    renderTables();
}

updateSummary();
renderTables();
