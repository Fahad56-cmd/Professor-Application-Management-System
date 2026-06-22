import React, { useState } from "react";
import { createOpportunity } from "../../utils/api";

const CreateOpportunity = ({ onSuccess, onCancel }) => {
  const [formData, setFormData] = useState({
    title: "",
    type: "RESEARCH",
    domain: "",
    description: "",
    required_qualifications: "",
    min_zindex_threshold: 0,
    num_openings: 1,
    deadline: "",
  });

  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]:
        name === "min_zindex_threshold" || name === "num_openings"
          ? parseFloat(value) || 0
          : value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      await createOpportunity({
        ...formData,
        min_zindex_threshold: Math.min(
          100,
          Math.max(0, parseFloat(formData.min_zindex_threshold) || 0)
        ),
        num_openings: Math.max(1, parseInt(formData.num_openings) || 1),
      });
      onSuccess();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        padding: "2rem",
        maxWidth: "600px",
        margin: "0 auto",
        border: "1px solid #ddd",
        borderRadius: "8px",
      }}
    >
      <h2>Create Opportunity</h2>

      {error && (
        <div style={{ color: "red", marginBottom: "1rem" }}>
          Error: {error}
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: "1rem" }}>
          <label>
            Title *
            <input
              type="text"
              name="title"
              value={formData.title}
              onChange={handleChange}
              required
              style={{
                width: "100%",
                padding: "0.5rem",
                marginTop: "0.25rem",
                boxSizing: "border-box",
              }}
            />
          </label>
        </div>

        <div style={{ marginBottom: "1rem" }}>
          <label>
            Type *
            <select
              name="type"
              value={formData.type}
              onChange={handleChange}
              required
              style={{
                width: "100%",
                padding: "0.5rem",
                marginTop: "0.25rem",
                boxSizing: "border-box",
              }}
            >
              <option value="RESEARCH">Research</option>
              <option value="SCHOLARSHIP">Scholarship</option>
              <option value="JOB">Job</option>
            </select>
          </label>
        </div>

        <div style={{ marginBottom: "1rem" }}>
          <label>
            Domain *
            <input
              type="text"
              name="domain"
              value={formData.domain}
              onChange={handleChange}
              placeholder="e.g., Machine Learning, Biology"
              required
              style={{
                width: "100%",
                padding: "0.5rem",
                marginTop: "0.25rem",
                boxSizing: "border-box",
              }}
            />
          </label>
        </div>

        <div style={{ marginBottom: "1rem" }}>
          <label>
            Description *
            <textarea
              name="description"
              value={formData.description}
              onChange={handleChange}
              required
              rows={4}
              style={{
                width: "100%",
                padding: "0.5rem",
                marginTop: "0.25rem",
                boxSizing: "border-box",
              }}
            />
          </label>
        </div>

        <div style={{ marginBottom: "1rem" }}>
          <label>
            Required Qualifications
            <textarea
              name="required_qualifications"
              value={formData.required_qualifications}
              onChange={handleChange}
              rows={2}
              style={{
                width: "100%",
                padding: "0.5rem",
                marginTop: "0.25rem",
                boxSizing: "border-box",
              }}
            />
          </label>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem", marginBottom: "1rem" }}>
          <div>
            <label>
              Min Z-Index Threshold
              <input
                type="number"
                name="min_zindex_threshold"
                value={formData.min_zindex_threshold}
                onChange={handleChange}
                min="0"
                max="100"
                step="0.1"
                style={{
                  width: "100%",
                  padding: "0.5rem",
                  marginTop: "0.25rem",
                  boxSizing: "border-box",
                }}
              />
            </label>
          </div>

          <div>
            <label>
              Number of Openings *
              <input
                type="number"
                name="num_openings"
                value={formData.num_openings}
                onChange={handleChange}
                min="1"
                required
                style={{
                  width: "100%",
                  padding: "0.5rem",
                  marginTop: "0.25rem",
                  boxSizing: "border-box",
                }}
              />
            </label>
          </div>
        </div>

        <div style={{ marginBottom: "1rem" }}>
          <label>
            Deadline *
            <input
              type="date"
              name="deadline"
              value={formData.deadline}
              onChange={handleChange}
              required
              style={{
                width: "100%",
                padding: "0.5rem",
                marginTop: "0.25rem",
                boxSizing: "border-box",
              }}
            />
          </label>
        </div>

        <div style={{ display: "flex", gap: "1rem", justifyContent: "flex-end" }}>
          <button
            type="button"
            onClick={onCancel}
            style={{
              padding: "0.5rem 1rem",
              backgroundColor: "#ccc",
              border: "none",
              borderRadius: "4px",
              cursor: "pointer",
            }}
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={loading}
            style={{
              padding: "0.5rem 1rem",
              backgroundColor: "#4CAF50",
              color: "white",
              border: "none",
              borderRadius: "4px",
              cursor: "pointer",
            }}
          >
            {loading ? "Creating..." : "Create Opportunity"}
          </button>
        </div>
      </form>
    </div>
  );
};

export default CreateOpportunity;
