import React, { useState, useEffect } from "react";
import { getOpenOpportunities, getOpportunityDetail, applyToOpportunity, getMyApplications } from "../../utils/api";

const STATUS_COLORS = {
  APPLIED: { background: "#e3f2fd", color: "#1565c0" },
  SHORTLISTED: { background: "#e8f5e9", color: "#2e7d32" },
  ACCEPTED: { background: "#f3e5f5", color: "#6a1b9a" },
  REJECTED: { background: "#ffebee", color: "#c62828" },
  ASSESSMENT_PENDING: { background: "#fff3e0", color: "#e65100" },
  INTERVIEW_SCHEDULED: { background: "#fce4ec", color: "#880e4f" },
};

const StatusBadge = ({ status }) => {
  const colors = STATUS_COLORS[status] || { background: "#f5f5f5", color: "#333" };
  return (
    <span style={{
      display: "inline-block",
      padding: "0.2rem 0.6rem",
      borderRadius: "12px",
      fontSize: "0.8rem",
      fontWeight: "bold",
      ...colors,
    }}>{status}</span>
  );
};

const StudentOpportunities = () => {
  const [tab, setTab] = useState("browse");
  const [opportunities, setOpportunities] = useState([]);
  const [selectedOpp, setSelectedOpp] = useState(null);
  const [typeFilter, setTypeFilter] = useState("");
  const [domainFilter, setDomainFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [myApps, setMyApps] = useState([]);
  const [myAppsLoading, setMyAppsLoading] = useState(false);
  const [applying, setApplying] = useState(false);

  useEffect(() => {
    if (tab === "browse") {
      loadOpportunities();
    }
  }, [typeFilter, domainFilter, tab]);

  useEffect(() => {
    if (tab === "my-applications") {
      loadMyApplications();
    }
  }, [tab]);

  const loadOpportunities = async () => {
    setLoading(true);
    setError(null);
    try {
      const filters = {};
      if (typeFilter) filters.opp_type = typeFilter;
      if (domainFilter) filters.domain = domainFilter;
      const data = await getOpenOpportunities(filters);
      setOpportunities(data || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const loadMyApplications = async () => {
    setMyAppsLoading(true);
    setError(null);
    try {
      const data = await getMyApplications();
      setMyApps(data || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setMyAppsLoading(false);
    }
  };

  const handleViewDetails = async (opportunityId) => {
    setError(null);
    try {
      const detail = await getOpportunityDetail(opportunityId);
      setSelectedOpp(detail);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleApply = async () => {
    if (selectedOpp.alreadyApplied) {
      alert("You have already applied to this opportunity.");
      return;
    }
    const motivation = window.prompt("Optional: Enter a brief motivation statement (or leave blank)");
    if (motivation === null) return; // user cancelled
    setApplying(true);
    try {
      await applyToOpportunity(selectedOpp.opportunity_id, motivation);
      setSelectedOpp({ ...selectedOpp, alreadyApplied: true });
      alert("Application submitted successfully!");
    } catch (err) {
      alert(err.message);
    } finally {
      setApplying(false);
    }
  };

  const tabBtnStyle = (active) => ({
    padding: "0.5rem 1.25rem",
    border: "none",
    borderBottom: active ? "3px solid #4CAF50" : "3px solid transparent",
    backgroundColor: "transparent",
    fontWeight: active ? "bold" : "normal",
    cursor: "pointer",
    fontSize: "1rem",
    color: active ? "#4CAF50" : "#666",
  });

  return (
    <div style={{ padding: "2rem" }}>
      {/* Tab Navigation */}
      <div style={{ display: "flex", gap: "0.5rem", marginBottom: "1.5rem", borderBottom: "2px solid #ddd" }}>
        <button
          onClick={() => { setTab("browse"); setSelectedOpp(null); setError(null); }}
          style={tabBtnStyle(tab === "browse")}
        >
          Browse Opportunities
        </button>
        <button
          onClick={() => { setTab("my-applications"); setSelectedOpp(null); setError(null); }}
          style={tabBtnStyle(tab === "my-applications")}
        >
          My Applications
        </button>
      </div>

      {error && (
        <div style={{ color: "red", marginBottom: "1rem", padding: "0.5rem", backgroundColor: "#fff3f3", borderRadius: "4px" }}>
          Error: {error}
        </div>
      )}

      {/* My Applications Tab */}
      {tab === "my-applications" && (
        <div>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
            <h2 style={{ margin: 0 }}>My Applications</h2>
            <button
              onClick={loadMyApplications}
              style={{ padding: "0.4rem 0.8rem", backgroundColor: "#2196F3", color: "white", border: "none", borderRadius: "4px", cursor: "pointer" }}
            >
              Refresh
            </button>
          </div>
          {myAppsLoading ? (
            <p>Loading your applications...</p>
          ) : myApps.length === 0 ? (
            <p style={{ color: "#666" }}>You haven't applied to any opportunities yet. Browse and apply from the Browse tab.</p>
          ) : (
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr style={{ backgroundColor: "#f2f2f2" }}>
                  <th style={{ border: "1px solid #ddd", padding: "0.5rem", textAlign: "left" }}>Opportunity</th>
                  <th style={{ border: "1px solid #ddd", padding: "0.5rem", textAlign: "left" }}>Type</th>
                  <th style={{ border: "1px solid #ddd", padding: "0.5rem", textAlign: "left" }}>Domain</th>
                  <th style={{ border: "1px solid #ddd", padding: "0.5rem", textAlign: "left" }}>Status</th>
                  <th style={{ border: "1px solid #ddd", padding: "0.5rem", textAlign: "left" }}>Applied On</th>
                </tr>
              </thead>
              <tbody>
                {myApps.map(app => (
                  <tr key={app.application_id}>
                    <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>{app.opportunity_title}</td>
                    <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>{app.opportunity_type}</td>
                    <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>{app.opportunity_domain}</td>
                    <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                      <StatusBadge status={app.status} />
                    </td>
                    <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                      {new Date(app.submitted_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* Browse Tab - Detail View */}
      {tab === "browse" && selectedOpp && (
        <div style={{ maxWidth: "800px", margin: "0 auto" }}>
          <button
            onClick={() => setSelectedOpp(null)}
            style={{
              marginBottom: "1rem",
              padding: "0.5rem 1rem",
              backgroundColor: "#666",
              color: "white",
              border: "none",
              borderRadius: "4px",
              cursor: "pointer",
            }}
          >
            ← Back to List
          </button>

          <div style={{ border: "1px solid #ddd", borderRadius: "8px", padding: "1.5rem" }}>
            <h2>{selectedOpp.title}</h2>
            <p style={{ color: "#666", marginBottom: "1rem" }}>
              Posted by Professor • {new Date(selectedOpp.created_at).toLocaleDateString()}
            </p>

            <div style={{ marginBottom: "1rem" }}>
              <strong>Type:</strong> {selectedOpp.type}
            </div>
            <div style={{ marginBottom: "1rem" }}>
              <strong>Domain:</strong> {selectedOpp.domain}
            </div>
            <div style={{ marginBottom: "1rem" }}>
              <strong>Number of Openings:</strong> {selectedOpp.num_openings}
            </div>
            <div style={{ marginBottom: "1rem" }}>
              <strong>Deadline:</strong> {new Date(selectedOpp.deadline).toLocaleDateString()}
            </div>
            <div style={{ marginBottom: "1rem" }}>
              <strong>Min Z-Index Threshold:</strong> {selectedOpp.min_zindex_threshold}
            </div>

            <div style={{ marginTop: "1.5rem" }}>
              <h3>Description</h3>
              <p>{selectedOpp.description}</p>
            </div>

            {selectedOpp.required_qualifications && (
              <div style={{ marginTop: "1rem" }}>
                <h3>Required Qualifications</h3>
                <p>{selectedOpp.required_qualifications}</p>
              </div>
            )}

            <button
              onClick={handleApply}
              disabled={applying || selectedOpp.alreadyApplied}
              style={{
                marginTop: "2rem",
                padding: "0.75rem 1.5rem",
                backgroundColor: selectedOpp.alreadyApplied ? "#9e9e9e" : "#4CAF50",
                color: "white",
                border: "none",
                borderRadius: "4px",
                cursor: selectedOpp.alreadyApplied ? "default" : "pointer",
                fontSize: "1rem",
              }}
            >
              {applying ? "Submitting..." : selectedOpp.alreadyApplied ? "✓ Applied" : "Apply Now"}
            </button>
          </div>
        </div>
      )}

      {/* Browse Tab - List View */}
      {tab === "browse" && !selectedOpp && (
        <div>
          <h2>Available Opportunities</h2>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: "1rem", marginBottom: "2rem" }}>
            <div>
              <label>
                Filter by Type:
                <select
                  value={typeFilter}
                  onChange={(e) => setTypeFilter(e.target.value)}
                  style={{ width: "100%", padding: "0.5rem", marginTop: "0.25rem" }}
                >
                  <option value="">All Types</option>
                  <option value="RESEARCH">Research</option>
                  <option value="SCHOLARSHIP">Scholarship</option>
                  <option value="JOB">Job</option>
                </select>
              </label>
            </div>

            <div>
              <label>
                Filter by Domain:
                <input
                  type="text"
                  value={domainFilter}
                  onChange={(e) => setDomainFilter(e.target.value)}
                  placeholder="e.g., AI, Biology"
                  style={{ width: "100%", padding: "0.5rem", marginTop: "0.25rem" }}
                />
              </label>
            </div>

            <div style={{ alignSelf: "flex-end" }}>
              <button
                onClick={loadOpportunities}
                style={{ width: "100%", padding: "0.5rem", backgroundColor: "#2196F3", color: "white", border: "none", borderRadius: "4px", cursor: "pointer" }}
              >
                Search
              </button>
            </div>
          </div>

          {loading ? (
            <p>Loading opportunities...</p>
          ) : opportunities.length === 0 ? (
            <p>No open opportunities found matching your criteria.</p>
          ) : (
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))", gap: "1rem" }}>
              {opportunities.map((opp) => (
                <div
                  key={opp.opportunity_id}
                  style={{ border: "1px solid #ddd", borderRadius: "8px", padding: "1rem", boxShadow: "0 2px 4px rgba(0,0,0,0.1)" }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <h3 style={{ margin: 0 }}>{opp.title}</h3>
                    <div style={{ padding: "0.25rem 0.5rem", borderRadius: "12px", backgroundColor: "#e8f5e9", color: "#2e7d32", fontWeight: "600", fontSize: "0.8rem" }}>
                      {opp.status}
                    </div>
                  </div>
                  <p style={{ color: "#666", margin: "0.5rem 0" }}>
                    <strong>{opp.type}</strong> • {opp.domain}
                  </p>
                  <p style={{ margin: "0.5rem 0" }}>
                    <strong>Openings:</strong> {opp.num_openings}
                  </p>
                  <p style={{ margin: "0.5rem 0" }}>
                    <strong>Deadline:</strong> {new Date(opp.deadline).toLocaleDateString()}
                  </p>
                  <p style={{ margin: "0.5rem 0", color: "#888", fontSize: "0.9rem" }}>
                    Min Score: {opp.min_zindex_threshold}
                  </p>
                  <button
                    onClick={() => handleViewDetails(opp.opportunity_id)}
                    style={{ marginTop: "1rem", width: "100%", padding: "0.5rem", backgroundColor: "#4CAF50", color: "white", border: "none", borderRadius: "4px", cursor: "pointer" }}
                  >
                    View Details
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default StudentOpportunities;
