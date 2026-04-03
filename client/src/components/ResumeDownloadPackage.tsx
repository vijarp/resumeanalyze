import { useState } from "react";
import type { LucideIcon } from "lucide-react";
import {
  Download,
  FileText,
  Folder,
  CheckCircle,
  Code,
  FileJson,
} from "lucide-react";
import { buildResumeIntelligenceZip } from "../lib/buildResumeZip";

const ResumeDownloadPackage = () => {
  const [downloaded, setDownloaded] = useState(false);
  const [busy, setBusy] = useState(false);

  const handleDownload = async () => {
    setBusy(true);
    try {
      const blob = await buildResumeIntelligenceZip();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "resume-intelligence-dashboard.zip";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      setDownloaded(true);
    } finally {
      setBusy(false);
    }
  };

  const FileItem = ({
    name,
    icon: Icon,
    description,
    type,
  }: {
    name: string;
    icon: LucideIcon;
    description: string;
    type: string;
  }) => (
    <div className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
      <Icon className="w-5 h-5 text-blue-600 mt-0.5 flex-shrink-0" />
      <div className="flex-1 min-w-0">
        <div className="flex items-center space-x-2">
          <code className="text-sm font-mono text-gray-800">{name}</code>
          <span className="text-xs text-gray-500 px-2 py-0.5 bg-gray-200 rounded">
            {type}
          </span>
        </div>
        <p className="text-xs text-gray-600 mt-1">{description}</p>
      </div>
    </div>
  );

  return (
    <div className="max-w-4xl mx-auto p-6 bg-white min-h-screen">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          📊 Resume Intelligence Dashboard
        </h1>
        <p className="text-gray-600">
          Complete production-style ML project package
        </p>
      </div>

      <div className="mb-8 p-6 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl border-2 border-blue-200">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-xl font-bold text-gray-900 mb-2">
              Download complete package
            </h2>
            <p className="text-sm text-gray-600">
              ZIP includes Streamlit app, core Python modules, data, and docs
              from this repo
            </p>
          </div>
          <Download className="w-12 h-12 text-blue-600" />
        </div>

        <button
          type="button"
          onClick={() => void handleDownload()}
          disabled={busy}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-60 text-white font-semibold py-3 px-6 rounded-lg transition-colors flex items-center justify-center space-x-2"
        >
          <Download className="w-5 h-5" />
          <span>{busy ? "Building ZIP…" : "Download resume-intelligence-dashboard.zip"}</span>
        </button>

        {downloaded && (
          <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-lg flex items-center space-x-2 text-green-800">
            <CheckCircle className="w-5 h-5" />
            <span className="text-sm font-medium">
              Downloaded. Extract and run <code className="mx-1 bg-green-100 px-1 rounded">streamlit run app.py</code> after installing dependencies.
            </span>
          </div>
        )}
      </div>

      <div className="mb-8">
        <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center space-x-2">
          <Folder className="w-5 h-5 text-blue-600" />
          <span>What&apos;s included</span>
        </h3>

        <div className="space-y-4">
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">Root</h4>
            <div className="space-y-2">
              <FileItem
                name="app.py"
                icon={Code}
                description="Main Streamlit application"
                type="Python"
              />
              <FileItem
                name="requirements.txt"
                icon={FileText}
                description="Python dependencies"
                type="Config"
              />
              <FileItem
                name="README.md"
                icon={FileText}
                description="Setup and layout"
                type="Markdown"
              />
            </div>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">
              Core (core/)
            </h4>
            <div className="space-y-2">
              <FileItem
                name="core/__init__.py"
                icon={Code}
                description="Package exports"
                type="Python"
              />
              <FileItem
                name="core/utils.py"
                icon={Code}
                description="Text cleaning and extraction helpers"
                type="Python"
              />
              <FileItem
                name="core/parser.py"
                icon={Code}
                description="PDF/DOCX parsing"
                type="Python"
              />
              <FileItem
                name="core/models.py"
                icon={Code}
                description="Embeddings + optional Ridge predictor"
                type="Python"
              />
              <FileItem
                name="core/features.py"
                icon={Code}
                description="Skills, impact, writing, design signals"
                type="Python"
              />
              <FileItem
                name="core/scoring.py"
                icon={Code}
                description="Weighted scoring engine"
                type="Python"
              />
            </div>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">
              Data (data/)
            </h4>
            <div className="space-y-2">
              <FileItem
                name="data/skills_taxonomy.json"
                icon={FileJson}
                description="Skill phrases for matching"
                type="JSON"
              />
            </div>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">
              Documentation
            </h4>
            <div className="space-y-2">
              <FileItem
                name="QUICKSTART.md"
                icon={FileText}
                description="Short setup"
                type="Markdown"
              />
              <FileItem
                name="IMPLEMENTATION_GUIDE.md"
                icon={FileText}
                description="Technical notes"
                type="Markdown"
              />
              <FileItem
                name="PROJECT_SUMMARY.md"
                icon={FileText}
                description="Elevator pitch"
                type="Markdown"
              />
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-8">
        <div className="p-4 bg-blue-50 rounded-lg text-center">
          <div className="text-2xl font-bold text-blue-600">6</div>
          <div className="text-sm text-gray-600">Core modules</div>
        </div>
        <div className="p-4 bg-green-50 rounded-lg text-center">
          <div className="text-2xl font-bold text-green-600">8</div>
          <div className="text-sm text-gray-600">Analytics tabs</div>
        </div>
        <div className="p-4 bg-purple-50 rounded-lg text-center">
          <div className="text-2xl font-bold text-purple-600">1×</div>
          <div className="text-sm text-gray-600">ZIP download</div>
        </div>
      </div>

      <div className="bg-gray-50 rounded-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-3">Next steps</h3>
        <ol className="space-y-2 text-sm text-gray-700 list-decimal list-inside">
          <li>Extract the ZIP and open a terminal in that folder.</li>
          <li>
            <code className="bg-gray-200 px-1 rounded">python -m venv venv</code>{" "}
            then activate it.
          </li>
          <li>
            <code className="bg-gray-200 px-1 rounded">pip install -r requirements.txt</code>
          </li>
          <li>
            <code className="bg-gray-200 px-1 rounded">streamlit run app.py</code>
          </li>
        </ol>
      </div>

      <div className="mt-8 p-6 bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg border border-purple-200">
        <h3 className="text-lg font-bold text-gray-900 mb-3">Key features</h3>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <div className="flex items-center space-x-2">
            <CheckCircle className="w-4 h-4 text-green-600" />
            <span>Six weighted scoring components</span>
          </div>
          <div className="flex items-center space-x-2">
            <CheckCircle className="w-4 h-4 text-green-600" />
            <span>Eight Streamlit analytics views</span>
          </div>
          <div className="flex items-center space-x-2">
            <CheckCircle className="w-4 h-4 text-green-600" />
            <span>Sentence-transformer embeddings</span>
          </div>
          <div className="flex items-center space-x-2">
            <CheckCircle className="w-4 h-4 text-green-600" />
            <span>CSV export from rankings</span>
          </div>
        </div>
      </div>

      <div className="mt-6 text-center text-sm text-gray-500">
        <p>Portfolio-style resume analysis demo</p>
      </div>
    </div>
  );
};

export default ResumeDownloadPackage;
