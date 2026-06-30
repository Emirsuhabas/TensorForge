import mongoose from "mongoose";

const aiExplanationSchema = new mongoose.Schema(
  {
    userId: { type: mongoose.Schema.Types.ObjectId, ref: "User", required: true, index: true },
    calculationId: { type: mongoose.Schema.Types.ObjectId, ref: "Calculation" },
    type: { type: String, enum: ["explain", "validate-input", "suggest-metric"], required: true },
    prompt: { type: mongoose.Schema.Types.Mixed },
    response: { type: mongoose.Schema.Types.Mixed },
    provider: { type: String, default: "fallback" },
  },
  { timestamps: true }
);

export default mongoose.model("AIExplanation", aiExplanationSchema);
