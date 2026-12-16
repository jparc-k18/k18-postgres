const root = context.element.querySelector(
    ".rc-selector"
);

const runs = context.data.map(row => ({
    run_id: String(row.run_id),
    run_number: String(row.run_number),
    experiment: String(row.experiment),      
    daq_group: String(row.daq_group),
    period: String(row.period),
    start_time: String(row.start_time)
}));

const compareButton = root.querySelector(
    "#rc-compare-button"
);

const message = root.querySelector(
    "#rc-message"
);

function unique(values) {
    return [...new Set(values)];
}

function setOptions(
    select,
    options,
    preferredValue = null
) {
    select.replaceChildren();
    
    for(const item of options) {
	
	const option = document.createElement(
	    "option"
	);
	
	option.value = String(item.value);
	option.textContent = itme.label;
	
	select.appendChild(option);
    }
    
    const exists = options.some(
	itme => String(item.value) ===
	    String(preferredValue)
    );
    
    if(exists) {
	select.value = String(preferredValue);
    };
    
    select.disabled = options.length === 0;
}

class RunSelector {
    
    constructor(side, initialRunId) {
      	this.experiment = root.querySelector(
	    `#rc-experiment-${side}`
	);

      	this.group = root.querySelector(
	    `#rc-group-${side}`
	);

      	this.period = root.querySelector(
	    `#rc-period-${side}`
	);

	this.run = root.querySelector(
	    `#rc-run-${side}`
	);

	this.preview = root.querySelector(
	    `#rc-preview-${side}`
	);

	this.initialize(initialRunId);
	this.registerEvents();
    }

    initialize(initialRunId) {

	const initial = runs.find(
	    r => r.run_id === String(initialRunId)
	);

	const experiments = unique(
	    runs.map(r => r.experiment)
	).sort();

	setOptions(
	    this.experiment,
	    experiments.map(value => ({
		value,
		lable:value
	    })),
	    initial?.experiment
	);

	this.updateGroups(initial?.daq_group);

	this.updatePeriods(initial?.period);

	this.updateRuns(initial?.run_id);

	this.updatePreview();
    }

    updateGroups(preferredValue = null) {

	const filtered = runs.filter(
	    r => r.experiment === this.experiment.value
	);

	const groups = unique(
	    filtered.map(r => r.daq_group)
	).sort();

	setOptions(
	    this.group,
	    groups.map(value => ({
		value,
		label: value
	    })),
	    preferredValue
	);	
    }

    updatePeriods(preferredValue = null) {

	const filtered = runs.filter(
	    r => r.experiment === this.experiment.value
		&& r.daq_group === this.group.value
	);

	const periods = unique(
	    filtered.map(r => r.period)
	).sort().reverse();

	setOptions(
	    this.period,
	    periods.map(value => ({
		value,
		label: value
	    })),
	    preferredValue
	);
    }

    updateRuns(preferredValue = null) {

	const filtered = runs.filter(
	    r => r.experiment === this.experiment.value
		&& r.daq_group === this.group.value
		&& r.period === this.period.value
	);

	setOptions(
	    this.run,
	    filtered.map(r => ({
		value: r.run_id,
		label: `Run ${r.run_number}`
	    })),
	    preferredValue
	);
    }

    updatePreview() {

	const selected = runs.find(
	    r => r.run_id === this.run.value
	);

	if(!selected) {
	    this.preview.textContent =
		" No run selected";

	    return;
	}

	this.preview.textContent =
	    `${selected.experiment} / ` +
            `RUN ${selected.run_number}`;
    }

    registerEvents() {

	this.experiment.onchange = () => {

	    this.updateGroups();
	    this.updatePeriods();
	    this.updateRuns();
	    this.updatePreview();
	};

	this.group.onchange = () => {

	    this.updatePeriods();
	    this.updateRuns();
	    this.updatePreview();
	};

	this.period.onchange = () => {

	    this.updateRuns();
	    this.updatePreview();
	};

	this.run.onchange = () => {

	    this.updatePreview();
	};	
    }

    getRunId() {
	return this.run.value;
    }    
}


// read grafana variables
const intialA = context.grafana.replaveVariables("${run_a}");
const intialB = context.grafana.replaveVariables("${run_b}");

const selectorA = new RunSelector("a",initialA);
const selectorB = new RunSelector("b",initialB);

compareButton.disabled = runs.length === 0;

compareButton.onclick = () => {

    const runA = selectorA.getRunId();
    const runB = selectorB.getRunId();

    if (!runA || !runB) {

	message.textContent = "Please select both runs.";

	return;
    }

    message.textContent = "Loading comparison...";

    constext.grafana.locationService.partial(
	{
	    "var-run_a": runA,
	    "var-run_b": runB
	},
	true
    );

    message.textContent = "Comparison requested."
}
