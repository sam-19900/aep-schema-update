// AEP Schema Updater JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('schemaUpdateForm');
    const dataTypeSelect = document.getElementById('dataType');
    const arrayItemsGroup = document.getElementById('arrayItemsGroup');
    
    // Show/hide array items type when array is selected
    dataTypeSelect.addEventListener('change', function() {
        if (this.value === 'array') {
            arrayItemsGroup.style.display = 'block';
        } else {
            arrayItemsGroup.style.display = 'none';
        }
    });
    
    // Handle form submission
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Get form data
        const formData = getFormData();
        
        // Validate
        if (!validateForm(formData)) {
            return;
        }
        
        // Show loading state
        showLoading();
        
        try {
            // Send request
            const response = await fetch('/api/update-schema', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });
            
            const result = await response.json();
            
            // Display results
            displayResults(result);
            
        } catch (error) {
            displayError('Failed to update schema: ' + error.message);
        } finally {
            hideLoading();
        }
    });
});

function getFormData() {
    const formData = {
        schema_id: document.getElementById('schemaId').value.trim(),
        field_path: document.getElementById('fieldPath').value.trim().replace(/\./g, '/'),
        data_type: document.getElementById('dataType').value,
        description: document.getElementById('description').value.trim(),
        sandboxes: []
    };
    
    // Get selected sandboxes
    const sandboxCheckboxes = document.querySelectorAll('input[name="sandboxes"]:checked');
    sandboxCheckboxes.forEach(checkbox => {
        formData.sandboxes.push(checkbox.value);
    });
    
    // Add optional fields
    const title = document.getElementById('title').value.trim();
    if (title) formData.title = title;
    
    const format = document.getElementById('format').value.trim();
    if (format) formData.format = format;
    
    const defaultValue = document.getElementById('defaultValue').value.trim();
    if (defaultValue) formData.default = defaultValue;
    
    const minValue = document.getElementById('minValue').value;
    if (minValue) formData.minimum = parseFloat(minValue);
    
    const maxValue = document.getElementById('maxValue').value;
    if (maxValue) formData.maximum = parseFloat(maxValue);
    
    const minLength = document.getElementById('minLength').value;
    if (minLength) formData.minLength = parseInt(minLength);
    
    const maxLength = document.getElementById('maxLength').value;
    if (maxLength) formData.maxLength = parseInt(maxLength);
    
    const pattern = document.getElementById('pattern').value.trim();
    if (pattern) formData.pattern = pattern;
    
    const enumValues = document.getElementById('enumValues').value.trim();
    if (enumValues) {
        formData.enum = enumValues.split(',').map(v => v.trim()).filter(v => v);
    }
    
    // Handle array items
    if (formData.data_type === 'array') {
        const arrayItemType = document.getElementById('arrayItemType').value;
        formData.items = { type: arrayItemType };
    }
    
    return formData;
}

function validateForm(formData) {
    if (!formData.schema_id) {
        alert('Please enter a Schema ID');
        return false;
    }
    
    if (!formData.field_path) {
        alert('Please enter a Field Path');
        return false;
    }
    
    if (!formData.data_type) {
        alert('Please select a Data Type');
        return false;
    }
    
    if (!formData.description) {
        alert('Please enter a Description');
        return false;
    }
    
    if (formData.sandboxes.length === 0) {
        alert('Please select at least one sandbox');
        return false;
    }
    
    return true;
}

function showLoading() {
    const submitBtn = document.querySelector('.btn-primary');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="loading"></span> Updating...';
}

function hideLoading() {
    const submitBtn = document.querySelector('.btn-primary');
    submitBtn.disabled = false;
    submitBtn.innerHTML = 'Update Schema';
}

function displayResults(result) {
    const resultsSection = document.getElementById('resultsSection');
    const resultsDiv = document.getElementById('results');
    
    resultsSection.style.display = 'block';
    resultsDiv.innerHTML = '';
    
    // Create summary
    const summary = document.createElement('div');
    summary.className = result.success ? 'result-success result-item' : 'result-error result-item';
    summary.innerHTML = `
        <h3>${result.success ? '✓ Success' : '⚠ Partial Success'}</h3>
        <p>${result.message}</p>
    `;
    resultsDiv.appendChild(summary);
    
    // Display individual sandbox results
    if (result.results) {
        Object.entries(result.results).forEach(([sandbox, sandboxResult]) => {
            const resultItem = document.createElement('div');
            resultItem.className = sandboxResult.success ? 'result-success result-item' : 'result-error result-item';
            
            let content = `
                <h3>${sandbox}</h3>
                <p><strong>Status:</strong> ${sandboxResult.success ? 'Success' : 'Failed'}</p>
                <p><strong>Message:</strong> ${sandboxResult.message}</p>
            `;
            
            if (sandboxResult.data) {
                content += `
                    <details>
                        <summary style="cursor: pointer; margin-top: 10px;">View Response Data</summary>
                        <pre>${JSON.stringify(sandboxResult.data, null, 2)}</pre>
                    </details>
                `;
            }
            
            resultItem.innerHTML = content;
            resultsDiv.appendChild(resultItem);
        });
    }
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function displayError(message) {
    const resultsSection = document.getElementById('resultsSection');
    const resultsDiv = document.getElementById('results');
    
    resultsSection.style.display = 'block';
    resultsDiv.innerHTML = `
        <div class="result-error result-item">
            <h3>⚠ Error</h3>
            <p>${message}</p>
        </div>
    `;
    
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function toggleAdvanced() {
    const advancedOptions = document.getElementById('advancedOptions');
    const toggleBtn = document.querySelector('.toggle-advanced');
    
    if (advancedOptions.style.display === 'none') {
        advancedOptions.style.display = 'block';
        toggleBtn.innerHTML = '▼ Advanced Options';
    } else {
        advancedOptions.style.display = 'none';
        toggleBtn.innerHTML = '▶ Advanced Options';
    }
}

function resetForm() {
    document.getElementById('schemaUpdateForm').reset();
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('advancedOptions').style.display = 'none';
    document.querySelector('.toggle-advanced').innerHTML = '▶ Advanced Options';
    document.getElementById('arrayItemsGroup').style.display = 'none';
}

// Test connection function (can be called from console or added as a button)
async function testConnection(sandbox) {
    try {
        const response = await fetch(`/api/test-connection/${sandbox}`);
        const result = await response.json();
        console.log(`Connection test for ${sandbox}:`, result);
        return result;
    } catch (error) {
        console.error(`Connection test failed for ${sandbox}:`, error);
        return { success: false, message: error.message };
    }
}

// List schemas function (can be called from console)
async function listSchemas(sandbox, limit = 50) {
    try {
        const response = await fetch(`/api/list-schemas/${sandbox}?limit=${limit}`);
        const result = await response.json();
        console.log(`Schemas in ${sandbox}:`, result);
        return result;
    } catch (error) {
        console.error(`Failed to list schemas in ${sandbox}:`, error);
        return { success: false, message: error.message };
    }
}

// Get schema function (can be called from console)
async function getSchema(sandbox, schemaId) {
    try {
        const response = await fetch(`/api/get-schema/${sandbox}/${encodeURIComponent(schemaId)}`);
        const result = await response.json();
        console.log(`Schema ${schemaId} in ${sandbox}:`, result);
        return result;
    } catch (error) {
        console.error(`Failed to get schema ${schemaId} in ${sandbox}:`, error);
        return { success: false, message: error.message };
    }
}

// Made with Bob
