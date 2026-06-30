import mongoose from "mongoose";

const aiInteractionSchema = new mongoose.Schema(
  {
    userId: { type: mongoose.Schema.Types.ObjectId, ref: "User", required: true, index: true },
    calculationId: { type: mongoose.Schema.Types.ObjectId, ref: "Calculation", default: null, index: true },
    type: {
      type: String,
      enum: ["explain", "validate-input", "suggest-metric", "report-summary"],
      required: true,
      index: true,
    },
    provider: { type: String, default: "unknown" },
    model: { type: String, default: "" },
    promptPreview: { type: String, default: "" },
    response: { type: mongoose.Schema.Types.Mixed, default: {} },
    status: { type: String, enum: ["success", "error"], default: "success" },
    errorMessage: { type: String, default: "" },
    tokenUsage: { type: mongoose.Schema.Types.Mixed, default: {} },
  },
  { timestamps: true }
);

export default mongoose.model("AIInteraction", aiInteractionSchema);
