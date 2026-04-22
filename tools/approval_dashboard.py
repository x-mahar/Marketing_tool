from flask import Flask, render_template_string, request, jsonify
import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

_base_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
MCP_SERVER_URL = f"{_base_url.rstrip('/')}/mcp"
MCP_API_TOKEN = os.getenv("MCP_API_TOKEN", "token123")

app = Flask(__name__)

DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>A2R Lead Gen — Email Approval</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Segoe UI', sans-serif; background: #f0f2f5; color: #1a1a2e; }
        header { background: #1a1a2e; color: white; padding: 20px 40px; display: flex; justify-content: space-between; align-items: center; }
        header h1 { font-size: 1.4rem; }
        .stats { display: flex; gap: 30px; padding: 20px 40px; background: white; border-bottom: 1px solid #e0e0e0; }
        .stat { text-align: center; }
        .stat .number { font-size: 2rem; font-weight: bold; color: #1a1a2e; }
        .stat .label { font-size: 0.8rem; color: #666; text-transform: uppercase; }
        .container { padding: 30px 40px; }
        .email-card { background: white; border-radius: 12px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); border-left: 4px solid #e0e0e0; }
        .email-card.pending { border-left-color: #ffa500; }
        .email-card.approved { border-left-color: #28a745; opacity: 0.7; }
        .email-card.rejected { border-left-color: #dc3545; opacity: 0.7; }
        .card-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 16px; }
        .company { font-size: 1.2rem; font-weight: bold; }
        .buyer { color: #666; font-size: 0.9rem; margin-top: 4px; }
        .email-address { font-size: 0.85rem; color: #0066cc; }
        .subject { font-weight: 600; margin-bottom: 8px; color: #333; }
        .body { background: #f8f9fa; border-radius: 8px; padding: 16px; font-size: 0.9rem; line-height: 1.6; white-space: pre-wrap; border: 1px solid #e0e0e0; }
        .body[contenteditable="true"] { outline: 2px solid #0066cc; background: #fff; }
        .actions { display: flex; gap: 12px; margin-top: 16px; }
        .btn { padding: 10px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 0.9rem; font-weight: 600; transition: all 0.2s; }
        .btn-approve { background: #28a745; color: white; }
        .btn-approve:hover { background: #218838; }
        .btn-reject { background: #dc3545; color: white; }
        .btn-reject:hover { background: #c82333; }
        .btn-edit { background: #f8f9fa; color: #333; border: 1px solid #ddd; }
        .btn-edit:hover { background: #e9ecef; }
        .status-badge { padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }
        .status-pending { background: #fff3cd; color: #856404; }
        .status-approved { background: #d4edda; color: #155724; }
        .status-rejected { background: #f8d7da; color: #721c24; }
        .no-email { color: #dc3545; font-size: 0.85rem; }
        .empty { text-align: center; padding: 60px; color: #999; }
    </style>
</head>
<body>
    <header>
        <h1>🚀 A2R Lead Gen — Email Approval Dashboard</h1>
        <span id="last-updated" style="font-size:0.85rem; opacity:0.7;"></span>
    </header>

    <div class="stats">
        <div class="stat">
            <div class="number" id="total-count">0</div>
            <div class="label">Total Drafts</div>
        </div>
        <div class="stat">
            <div class="number" id="pending-count" style="color:#ffa500">0</div>
            <div class="label">Pending</div>
        </div>
        <div class="stat">
            <div class="number" id="approved-count" style="color:#28a745">0</div>
            <div class="label">Approved & Sent</div>
        </div>
        <div class="stat">
            <div class="number" id="rejected-count" style="color:#dc3545">0</div>
            <div class="label">Rejected</div>
        </div>
        <div class="stat">
            <div class="number" id="no-email-count" style="color:#999">0</div>
            <div class="label">No Email Found</div>
        </div>
    </div>

    <div class="container" id="drafts-container">
        <div class="empty">Loading drafts...</div>
    </div>

    <script>
        let drafts = [];

        async function loadDrafts() {
            const res = await fetch('/api/drafts');
            drafts = await res.json();
            renderDrafts();
            updateStats();
            document.getElementById('last-updated').textContent = 
                'Last updated: ' + new Date().toLocaleTimeString();
        }

        function updateStats() {
            document.getElementById('total-count').textContent = drafts.length;
            document.getElementById('pending-count').textContent = 
                drafts.filter(d => d.status === 'pending' && d.buyer_email).length;
            document.getElementById('approved-count').textContent = 
                drafts.filter(d => d.status === 'approved').length;
            document.getElementById('rejected-count').textContent = 
                drafts.filter(d => d.status === 'rejected').length;
            document.getElementById('no-email-count').textContent = 
                drafts.filter(d => !d.buyer_email).length;
        }

        function renderDrafts() {
            const container = document.getElementById('drafts-container');
            if (drafts.length === 0) {
                container.innerHTML = '<div class="empty">No email drafts found. Run the pipeline first.</div>';
                return;
            }

            container.innerHTML = drafts.map((draft, i) => `
                <div class="email-card ${draft.status || 'pending'}" id="card-${i}">
                    <div class="card-header">
                        <div>
                            <div class="company">${draft.company_name}</div>
                            <div class="buyer">${draft.buyer_name} ${draft.buyer_title ? '— ' + draft.buyer_title : ''}</div>
                            ${draft.buyer_email 
                                ? `<div class="email-address">📧 ${draft.buyer_email}</div>`
                                : `<div class="no-email">⚠️ No email address found</div>`
                            }
                        </div>
                        <span class="status-badge status-${draft.status || 'pending'}">
                            ${(draft.status || 'pending').toUpperCase()}
                        </span>
                    </div>
                    <div class="subject">Subject: ${draft.subject}</div>
                    <div class="body" id="body-${i}" contenteditable="false">${draft.body}</div>
                    ${draft.buyer_email && (!draft.status || draft.status === 'pending') ? `
                    <div class="actions">
                        <button class="btn btn-approve" onclick="approveEmail(${i})">✅ Approve & Send</button>
                        <button class="btn btn-reject" onclick="rejectEmail(${i})">❌ Reject</button>
                        <button class="btn btn-edit" onclick="editEmail(${i})">✏️ Edit</button>
                    </div>` : ''}
                </div>
            `).join('');
        }

        async function approveEmail(index) {
            const draft = drafts[index];
            const body = document.getElementById(`body-${index}`).innerText;
            draft.body = body;

            const res = await fetch('/api/send', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({index, draft})
            });
            const result = await res.json();

            if (result.success) {
                drafts[index].status = 'approved';
                renderDrafts();
                updateStats();
                alert(`✅ Email sent to ${draft.buyer_name} at ${draft.company_name}`);
            } else {
                alert(`❌ Failed to send: ${result.error}`);
            }
        }

        function rejectEmail(index) {
            if (confirm('Reject this email?')) {
                drafts[index].status = 'rejected';
                saveDraftStatuses();
                renderDrafts();
                updateStats();
            }
        }

        function editEmail(index) {
            const bodyEl = document.getElementById(`body-${index}`);
            bodyEl.contentEditable = 'true';
            bodyEl.focus();
        }

        async function saveDraftStatuses() {
            await fetch('/api/save', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(drafts)
            });
        }

        loadDrafts();
        setInterval(loadDrafts, 30000);
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    return render_template_string(DASHBOARD_HTML)

@app.route('/api/drafts')
def get_drafts():
    drafts_path = "output/outreach_drafts.json"
    if not os.path.exists(drafts_path):
        return jsonify([])
    with open(drafts_path, "r") as f:
        data = json.load(f)
    return jsonify(data.get("drafts", []))

@app.route('/api/send', methods=['POST'])
def send_email():
    data = request.json
    draft = data.get("draft")

    try:
        response = requests.post(
            f"{MCP_SERVER_URL}?api_token={MCP_API_TOKEN}",
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "send_email",
                    "arguments": {
                        "to_email": draft["buyer_email"],
                        "to_name": draft["buyer_name"],
                        "subject": draft["subject"],
                        "text_content": draft["body"]
                    }
                }
            },
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            if "error" in result:
                return jsonify({"success": False, "error": result["error"]["message"]})
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "error": f"HTTP {response.status_code}"})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/save', methods=['POST'])
def save_drafts():
    drafts = request.json
    drafts_path = "output/outreach_drafts.json"
    with open(drafts_path, "r") as f:
        data = json.load(f)
    data["drafts"] = drafts
    with open(drafts_path, "w") as f:
        json.dump(data, f, indent=2)
    return jsonify({"success": True})


if __name__ == "__main__":
    print("🚀 A2R Approval Dashboard running at http://localhost:5000")
    app.run(debug=True, port=5000)