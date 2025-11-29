document.addEventListener("DOMContentLoaded", function() {
  const form = document.getElementById("navigateForm");
  // The result/container area for feedback to the user
  const cardRight = document.querySelector(".card-right");
  
  form.addEventListener("submit", async function(e) {
    e.preventDefault();

    const start = document.getElementById("startPoint").value;
    const destination = document.getElementById("destination").value;
    // Optionally, you could add an auto_bridge input (e.g. a checkbox)

    // Basic input validation
    if (!start || !destination) {
      showResult(`<span style="color:red;">Please enter both start point and destination.</span>`);
      return;
    }

    // Prepare payload
    const payload = {
      start: start,
      destination: destination,
      auto_bridge: false // Or true if you want (optional)
    };

    // Fetch POST to Flask API
    try {
      const res = await fetch("/route", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!res.ok) {
        const errMsg = await res.text();
        showResult(`<span style="color:red;">${errMsg || 'No route found.'}</span>`);
        return;
      }

      const data = await res.json();

      // Build result HTML
      let html = "";
      if (data.nodes && data.nodes.length > 0) {
        html += `
          <h3>Best Route:</h3>
          <p>${data.nodes.join(" → ")}</p>
        `;
        if (data.bus_routes && data.bus_routes.length > 0) {
          html += `<p><strong>Bus Routes:</strong> ${data.bus_routes.join(", ")}</p>`;
        }
      } else {
        html += `<span style="color:red;">No route found.</span>`;
      }

      // Show the route image
      if (data.image_b64) {
        html += `<h3>Map Path:</h3>
                 <img src="data:image/png;base64,${data.image_b64}" style="max-width:98%;border-radius:12px;box-shadow:0 2px 10px #0002;">`;
      }
      showResult(html);
    } catch (err) {
      showResult(`<span style="color:red;">Error: ${err.message || String(err)}</span>`);
    }
  });

  // Helper to set result HTML in .card-right (below the form)
  function showResult(html) {
    // Find a result container, or create one
    let resultDiv = document.getElementById("result");
    if (!resultDiv) {
      resultDiv = document.createElement("div");
      resultDiv.id = "result";
      cardRight.appendChild(resultDiv);
    }
    resultDiv.innerHTML = html;
  }
});
