// static/js/calculator.js - state pages: live recalculation, no Calculate button

document.addEventListener('DOMContentLoaded', function () {
    const incomeInput = document.getElementById('income');
    const filingSelect = document.getElementById('filing_status');
    const is1099Check = document.getElementById('is_1099');

    // Draw the chart for the server-rendered example right away.
    const canvas = document.getElementById('taxPieChart');
    if (canvas && canvas.dataset.takeHome) {
        renderTaxChart({
            take_home: canvas.dataset.takeHome,
            federal_tax: canvas.dataset.federal,
            state_tax: canvas.dataset.state,
            state_verified: true,
            fica_tax: canvas.dataset.fica,
            is_1099: false
        });
    }

    if (!incomeInput || !filingSelect) return;

    // Recalculate as the visitor types (short pause so we don't call on every key).
    let timer = null;
    const schedule = function () {
        clearTimeout(timer);
        timer = setTimeout(calculateTaxes, 350);
    };
    incomeInput.addEventListener('input', schedule);
    filingSelect.addEventListener('change', calculateTaxes);
    if (is1099Check) is1099Check.addEventListener('change', calculateTaxes);
});

let latestRequest = 0;

async function calculateTaxes() {
    const incomeInput = document.getElementById('income');
    const filingSelect = document.getElementById('filing_status');
    const is1099Check = document.getElementById('is_1099');
    const liveNote = document.getElementById('live_note');

    const income = parseFloat(incomeInput.value) || 0;
    const filingStatus = filingSelect.value;
    const is1099 = is1099Check ? is1099Check.checked : false;
    const stateSlug = window.location.pathname.replace(/\/$/, '').split('/').pop();

    if (income <= 0) {
        if (liveNote) liveNote.textContent = 'Enter an income above $0 to see your estimate.';
        return;
    }

    const requestId = ++latestRequest;
    try {
        const response = await fetch('/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                income: income,
                filing_status: filingStatus,
                state_slug: stateSlug,
                is_1099: is1099
            })
        });

        if (!response.ok) throw new Error('Server error');

        const data = await response.json();
        if (requestId !== latestRequest) return;  // a newer request is on its way

        updateResults(data, income);
        if (liveNote) liveNote.textContent = 'The result updates as you type.';
    } catch (err) {
        console.error(err);
        if (liveNote) liveNote.textContent = 'Sorry, the estimate could not update. Please try again.';
    }
}

function formatCurrency(amount) {
    return '$' + parseFloat(amount).toLocaleString('en-US', {minimumFractionDigits: 0, maximumFractionDigits: 0});
}

function updateResults(data, income) {
    document.getElementById('takehome').textContent = formatCurrency(data.take_home);
    const thLabel = document.getElementById('takehome_label');
    const stateName = data.state_name || 'State';
    if (thLabel) thLabel.textContent = data.state_verified
        ? 'after federal income tax, state tax and FICA'
        : 'after federal income tax and FICA (' + stateName + ' tax not included)';
    const exNote = document.getElementById('example_note');
    if (exNote) exNote.textContent = 'Your estimate: ' + formatCurrency(income) + (data.is_1099 ? ' self-employment income.' : ' in wages.');
    const exMath = document.getElementById('example_math');
    if (exMath) exMath.classList.add('d-none');
    document.getElementById('federal_tax').textContent = formatCurrency(data.federal_tax);
    // State tax shows only for states whose rates have been checked against
    // the state's own tax site (server sends state_verified).
    document.getElementById('state_tax').textContent = data.state_verified
        ? formatCurrency(data.state_tax)
        : stateName + ' tax not included yet';
    // Keep the server-rendered state math in step with the new numbers.
    if (data.state_verified && data.state_detail) {
        const sd = data.state_detail;
        [['sm_agi', sd.agi], ['sm_ded', sd.deduction], ['sm_ex', sd.exemptions], ['sm_fed', sd.federal_tax_deduction], ['sm_excl', sd.exclusion],
         ['sm_taxable', sd.taxable], ['sm_add', sd.addbacks], ['sm_before', sd.tax_before_credits], ['sm_credit', sd.credits],
         ['sm_tax', sd.tax]].forEach(function (p) {
            const el = document.getElementById(p[0]);
            if (el) el.textContent = formatCurrency(p[1]);
        });
    }
    const fica = document.getElementById('fica_tax');
    if (fica) fica.textContent = formatCurrency(data.fica_tax);
    const ficaLabel = document.getElementById('fica_label');
    if (ficaLabel) ficaLabel.textContent = data.is_1099 ? 'Self-Employment Tax' : 'FICA (Social Security + Medicare)';

    renderTaxChart(data, income);
}

function renderTaxChart(data, income) {
    const ctx = document.getElementById('taxPieChart');
    if (!ctx) return;

    if (window.taxChart) window.taxChart.destroy();

    const federal = parseFloat(data.federal_tax);
    const stateTax = data.state_verified ? parseFloat(data.state_tax) : 0;
    const ficaTax = parseFloat(data.fica_tax);
    const takeHome = parseFloat(data.take_home);

    window.taxChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Take-Home Pay', 'Federal Income Tax', 'State Tax', data.is_1099 ? 'Self-Employment Tax' : 'FICA'],
            datasets: [{
                data: [takeHome, federal, stateTax, ficaTax],
                backgroundColor: ['#10b981', '#ef4444', '#f59e0b', '#6366f1'],
                borderColor: '#1e2937',
                borderWidth: 6,
            }]
        },
        options: {
            responsive: true,
            cutout: '65%',
            plugins: {
                legend: { 
                    position: 'bottom', 
                    labels: { color: '#e2e8f0', font: { size: 14 } } 
                }
            }
        }
    });
}

// Share function used in results_partial.html
window.shareResults = function () {
    const text = `My ${document.title} results`;
    if (navigator.share) {
        navigator.share({ title: document.title, text: text, url: window.location.href });
    } else {
        navigator.clipboard.writeText(window.location.href);
        alert("✅ Link copied to clipboard!");
    }
};

