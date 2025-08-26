// This script is specifically for the new dashboard.html and its Tailwind-based classes.
document.addEventListener('DOMContentLoaded', function() {
    const itemTable = document.getElementById('invoice-items').getElementsByTagName('tbody')[0];
    const depositInput = document.getElementById('deposit');

    // Function to calculate and update the total for a single item row
    function updateItemTotal(row) {
        // Find the quantity and price inputs within the provided row
        const quantity = parseFloat(row.querySelector('.item-quantity').value) || 0;
        const price = parseFloat(row.querySelector('.item-unit-price').value) || 0;
        
        // Find the total input field for this row and update its value
        const totalInput = row.querySelector('.item-total');
        const total = quantity * price;
        totalInput.value = total.toFixed(2);
        
        // After updating the item's total, recalculate the grand totals
        calculateFinalTotal();
    }
    
    // Function to calculate and update all grand totals on the page
    function calculateFinalTotal() {
        let subtotal = 0;
        // Iterate through all item total inputs to get the subtotal
        document.querySelectorAll('.item-total').forEach(input => {
            subtotal += parseFloat(input.value) || 0;
        });

        // Update the subtotal display and hidden input
        document.getElementById('subtotal').textContent = subtotal.toFixed(2);
        document.getElementById('subtotal_value').value = subtotal.toFixed(2);

        // Calculate the total due by subtracting the deposit
        const deposit = parseFloat(depositInput.value) || 0;
        const totalDue = subtotal - deposit;

        // Update the total due display and hidden input
        document.getElementById('grand-total').textContent = totalDue.toFixed(2);
        document.getElementById('grand_total_value').value = totalDue.toFixed(2);
    }
    
    // Function to set up event listeners for a new item row
    function setupRowListeners(row) {
        const quantityInput = row.querySelector('.item-quantity');
        const priceInput = row.querySelector('.item-unit-price');

        // Listen for input changes on the quantity and price fields
        quantityInput.addEventListener('input', () => updateItemTotal(row));
        priceInput.addEventListener('input', () => updateItemTotal(row));
    }

    // Add new item row button event listener
    document.getElementById('add-item-btn').addEventListener('click', function() {
        // Clone the last row to create a new one
        const lastRow = itemTable.querySelector('tr:last-child');
        const newRow = lastRow.cloneNode(true);
        
        // Clear input values in the new row
        newRow.querySelectorAll('input').forEach(input => input.value = '');
        newRow.querySelector('.item-quantity').value = '1';
        newRow.querySelector('.item-unit-price').value = '0.00';
        newRow.querySelector('.item-total').value = '0.00';
        
        // Append the new row to the table body
        itemTable.appendChild(newRow);
        
        // Set up event listeners for the new row's inputs
        setupRowListeners(newRow);
        
        // Recalculate totals after adding a new row
        calculateFinalTotal();
    });

    // Remove item button event listener using event delegation
    itemTable.addEventListener('click', function(e) {
        if (e.target.closest('.remove-item-btn')) {
            // Check if there's more than one row before removing
            if (itemTable.querySelectorAll('tr').length > 1) {
                e.target.closest('tr').remove();
                calculateFinalTotal(); // Recalculate after removal
            } else {
                console.log('You must have at least one item.');
            }
        }
    });

    // Initial setup for existing rows and deposit input
    const initialRows = itemTable.getElementsByTagName('tr');
    for (let i = 0; i < initialRows.length; i++) {
        setupRowListeners(initialRows[i]);
    }
    
    // Add event listener for the deposit field to update totals
    depositInput.addEventListener('input', calculateFinalTotal);

    // Initial calculation when the page loads
    calculateFinalTotal();
});
