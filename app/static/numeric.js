// Keep out-of-range values visible for correction instead of changing loan terms.
for (const field of document.querySelectorAll('input[type="number"]:not([readonly])')) {
    field.addEventListener('beforeinput', event => {
        if (event.data && /[-+eE]/.test(event.data)) event.preventDefault();
    });

    const minimum = field.form?.elements.namedItem(field.name.replace(/^maximum_/, 'minimum_'));
    const paired = field.name.startsWith('maximum_') && minimum;
    const hint = document.createElement('div');
    hint.className = 'text-danger small';
    hint.id = field.id + '-range-error';
    hint.setAttribute('aria-live', 'polite');
    (field.closest('.input-group') || field).after(hint);
    field.setAttribute('aria-describedby', [field.getAttribute('aria-describedby'), hint.id].filter(Boolean).join(' '));

    function validate() {
        const reversed = paired && field.valueAsNumber < minimum.valueAsNumber;
        field.setCustomValidity(reversed ? 'Maximum must be at least the minimum.' : '');
        const invalid = !field.validity.valid && !field.validity.valueMissing;
        hint.textContent = invalid ? field.validationMessage : '';
        field.setAttribute('aria-invalid', String(invalid));
    }
    field.addEventListener('input', validate);
    if (paired) minimum.addEventListener('input', validate);
}
