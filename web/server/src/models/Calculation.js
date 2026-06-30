import mongoose from "mongoose";

const calculationSchema = new mongoose.Schema(
  {
    userId: { type: mongoose.Schema.Types.ObjectId, ref: "User", required: true, index: true },
    title: { type: String, default: "Untitled calculation" },
    dimension: { type: Number, required: true },
    coordinates: [{ type: String, required: true }],
    metricMatrix: [[String]],
    selectedOutputs: [{ type: String }],
    results: { type: mongoose.Schema.Types.Mixed, default: {} },
    status: { type: String, enum: ["success", "error"], default: "success" },
    errorMessage: { type: String, default: "" },
    calculationTimeMs: { type: Number, default: 0 },
    nonZeroComponents: { type: Number, default: 0 },
    warnings: [{ type: String }],
  },
  { timestamps: true }
);

export default mongoose.model("Calculation", calculationSchema);
