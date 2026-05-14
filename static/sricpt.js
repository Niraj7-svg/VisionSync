document.addEventListener("DOMContentLoaded", () => {
    
    const uploadForm = document.getElementById("uploadForm");
    
    uploadForm.addEventListener("submit", async (e) => {
        e.preventDefault(); 
        
        const nameInput = document.getElementById("studentName").value.trim();
        const photoInput = document.getElementById("studentPhoto").files[0];
        const btn = document.getElementById("submitBtn");

        if (!nameInput || !photoInput) return;

        const formData = new FormData();
        formData.append("name", nameInput);
        formData.append("photo", photoInput);

        btn.innerText = "Processing...";
        btn.style.backgroundColor = "#d2a8ff"; 

        try {
            const response = await fetch("/api/register", { method: "POST", body: formData });
            const result = await response.json();
            
            if (response.ok) {
                alert("✅ " + result.message);
                uploadForm.reset();
            } else {
                alert("❌ Error: " + result.error);
            }
        } catch (err) {
            alert("❌ Server Connection Failed.");
        } finally {
            btn.innerText = "Register Face";
            btn.style.backgroundColor = "var(--accent)";
        }
    });

    async function fetchLedger() {
        const ledgerList = document.getElementById("ledgerList");
        try {
            const response = await fetch("/api/ledger");
            
            // Check if Python crashed and returned an error
            if (!response.ok) {
                ledgerList.innerHTML = `<li class="ledger-item"><span style="color: #ff7b72;">Data Error (Check Terminal)</span></li>`;
                return;
            }

            const data = await response.json();

            if (data.length === 0) {
                ledgerList.innerHTML = `<li class="ledger-item"><span style="color: var(--text-muted);">No scans recorded yet today.</span></li>`;
                return;
            }

            ledgerList.innerHTML = "";
            data.forEach(entry => {
                const li = document.createElement("li");
                li.className = "ledger-item";
                li.innerHTML = `
                    <span><strong>${entry.name}</strong></span>
                    <span class="ledger-time" style="color: var(--accent); font-weight: bold; font-size: 0.9em;">${entry.time}</span>
                `;
                ledgerList.appendChild(li);
            });
        } catch (err) {
            ledgerList.innerHTML = `<li class="ledger-item"><span style="color: #ff7b72;">Connection Lost...</span></li>`;
        }
    }

    fetchLedger();
    setInterval(fetchLedger, 2000);
});