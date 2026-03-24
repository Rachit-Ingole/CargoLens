/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState, useEffect } from 'react';
import { 
  ShieldAlert, 
  Upload, 
  FileText, 
  Search, 
  CheckCircle2, 
  AlertTriangle, 
  ArrowRight, 
  Download, 
  RefreshCw,
  Zap,
  Box,
  Activity
} from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';
import { Page, ScanResult } from './types';

// --- Mock Data ---
const MOCK_RESULT: ScanResult = {
  imageUrl: 'https://picsum.photos/seed/cargo-xray/800/400',
  riskScore: 94,
  detections: [
    'Weapon-like shape detected (Lower Left)',
    'Undeclared Electronics (Central Cluster)',
    'Narcotics-like density (Organic Material Anomaly)'
  ],
  insight: 'The X-ray analysis revealed high-density metallic structures inconsistent with the declared "Textile Machinery" parts. Additionally, organic mass distribution suggests concealed biological or chemical substances within the structural cavities of the container.'
};

const PROCESSING_STEPS = [
  "Uploading encrypted telemetry...",
  "Preprocessing X-ray layers and enhancing image...",
  "Analyzing patterns for concealed contraband and anomalies...",
  "Cross-referencing declaration with visual features...",
  "Risk Score Finalized. Success!"
];

export default function App() {
  const [currentPage, setCurrentPage] = useState<Page>('landing');
  const [isProcessing, setIsProcessing] = useState(false);
  const [processStep, setProcessStep] = useState(0);
  const [uploadedImage, setUploadedImage] = useState<string | null>(null);
  const [uploadedPdf, setUploadedPdf] = useState<string | null>(null);

  // Handle simulated processing
  useEffect(() => {
    if (isProcessing) {
      const interval = setInterval(() => {
        setProcessStep((prev) => {
          if (prev < PROCESSING_STEPS.length - 1) {
            return prev + 1;
          }
          clearInterval(interval);
          return prev;
        });
      }, 1200);

      return () => clearInterval(interval);
    }
  }, [isProcessing]);

  // Auto-transition to results
  useEffect(() => {
    if (isProcessing && processStep === PROCESSING_STEPS.length - 1) {
      const timer = setTimeout(() => {
        setIsProcessing(false);
        setCurrentPage('results');
      }, 1000);
      return () => clearTimeout(timer);
    }
  }, [isProcessing, processStep]);

  const handleStartScanner = () => setCurrentPage('brain');
  const handleVerify = () => {
    if (uploadedImage && uploadedPdf) {
      setIsProcessing(true);
      setProcessStep(0);
    } else {
      alert("Please upload both X-ray image and Declaration PDF.");
    }
  };
  const handleReset = () => {
    setUploadedImage(null);
    setUploadedPdf(null);
    setCurrentPage('landing');
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b border-gray-100 py-4 px-6 flex justify-between items-center bg-white sticky top-0 z-50">
        <div className="flex items-center gap-2 cursor-pointer" onClick={handleReset}>
          <ShieldAlert className="text-blood-red w-8 h-8" />
          <span className="text-2xl font-bold tracking-tighter">CIIBS <span className="text-blood-red">AI</span></span>
        </div>
        <nav className="hidden md:flex gap-8 text-sm font-medium">
          <a href="#" className="hover:text-blood-red transition-colors">Operations</a>
          <a href="#" className="hover:text-blood-red transition-colors">Intelligence</a>
          <a href="#" className="hover:text-blood-red transition-colors">Compliance</a>
          <a href="#" className="hover:text-blood-red transition-colors text-blood-red">Analyst Portal</a>
        </nav>
      </header>

      <main className="flex-grow">
        <AnimatePresence mode="wait">
          {currentPage === 'landing' && (
            <LandingPage key="landing" onStart={handleStartScanner} />
          )}
          {currentPage === 'brain' && (
            <BrainPage 
              key="brain" 
              onVerify={handleVerify} 
              isProcessing={isProcessing}
              processStep={processStep}
              uploadedImage={uploadedImage}
              setUploadedImage={setUploadedImage}
              uploadedPdf={uploadedPdf}
              setUploadedPdf={setUploadedPdf}
            />
          )}
          {currentPage === 'results' && (
            <ResultsPage key="results" result={MOCK_RESULT} onNewScan={() => setCurrentPage('brain')} />
          )}
        </AnimatePresence>
      </main>

      {/* Footer */}
      <footer className="bg-charcoal text-white py-8 px-6">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="text-sm opacity-60">
            © 2026 CIIBS Security Systems. Classified Information.
          </div>
          <div className="flex gap-6 text-xs uppercase tracking-widest opacity-60">
            <a href="#" className="hover:opacity-100 transition-opacity">Privacy Protocol</a>
            <a href="#" className="hover:opacity-100 transition-opacity">Terms of Engagement</a>
            <a href="#" className="hover:opacity-100 transition-opacity">System Status</a>
          </div>
        </div>
      </footer>
    </div>
  );
}

// --- Page Components ---

function LandingPage({ onStart }: { onStart: () => void }) {
  return (
    <motion.div 
      initial={{ opacity: 0 }} 
      animate={{ opacity: 1 }} 
      exit={{ opacity: 0 }}
      className="max-w-7xl mx-auto px-6 py-20"
    >
      {/* Hero Section */}
      <div className="text-center mb-24">
        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <h1 className="text-5xl md:text-7xl mb-6 max-w-4xl mx-auto leading-tight">
            CIIBS: Advanced AI for National Border Security & Cargo Integrity
          </h1>
          <p className="text-xl text-gray-600 mb-10 max-w-2xl mx-auto">
            Automated detection of prohibited items, weapons, and narcotics using Deep Learning.
          </p>
          <button 
            onClick={onStart}
            className="bg-blood-gradient text-white px-10 py-5 rounded-sm font-bold text-lg uppercase tracking-wider hover:shadow-xl transition-all active:scale-95 flex items-center gap-3 mx-auto"
          >
            Launch Scanner Brain <ArrowRight className="w-5 h-5" />
          </button>
        </motion.div>
      </div>

      {/* The Challenge Section */}
      <div className="grid md:grid-cols-3 gap-8">
        {[
          {
            icon: <Box className="w-10 h-10 text-blood-red" />,
            title: "The Volume",
            desc: "Customs agencies scan massive volumes of cargo; manual review is slow, difficult, and inconsistent."
          },
          {
            icon: <Zap className="w-10 h-10 text-blood-red" />,
            title: "The Risk",
            desc: "Contraband and weapons-like shapes are expertly concealed in dense, noisy cargo images."
          },
          {
            icon: <Activity className="w-10 h-10 text-blood-red" />,
            title: "The Solution",
            desc: "Intelligent risk flagging and anomaly detection designed to support human decision-making and trust."
          }
        ].map((card, i) => (
          <motion.div 
            key={i}
            initial={{ y: 30, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ delay: 0.4 + (i * 0.1) }}
            className="p-8 border border-gray-100 bg-white hover:border-blood-red transition-colors group"
          >
            <div className="mb-6 group-hover:scale-110 transition-transform duration-300">{card.icon}</div>
            <h3 className="text-xl mb-4 uppercase tracking-tight">{card.title}</h3>
            <p className="text-charcoal opacity-80 leading-relaxed">{card.desc}</p>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
}

function BrainPage({ 
  onVerify, 
  isProcessing, 
  processStep,
  uploadedImage,
  setUploadedImage,
  uploadedPdf,
  setUploadedPdf
}: { 
  onVerify: () => void; 
  isProcessing: boolean;
  processStep: number;
  uploadedImage: string | null;
  setUploadedImage: (s: string) => void;
  uploadedPdf: string | null;
  setUploadedPdf: (s: string) => void;
}) {
  return (
    <motion.div 
      initial={{ opacity: 0 }} 
      animate={{ opacity: 1 }} 
      exit={{ opacity: 0 }}
      className="max-w-5xl mx-auto px-6 py-16"
    >
      <div className="flex items-center gap-4 mb-12">
        <div className="bg-blood-red p-3 text-white">
          <Search className="w-6 h-6" />
        </div>
        <div>
          <h2 className="text-3xl uppercase tracking-tighter">Scanner Brain</h2>
          <p className="text-sm text-gray-500">Input cargo telemetry for real-time analysis</p>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-8 mb-12">
        {/* Upload Box 1 */}
        <div 
          className={`border-dashed-custom p-12 flex flex-col items-center justify-center text-center transition-all cursor-pointer hover:bg-gray-50 ${uploadedImage ? 'border-blood-red bg-red-50' : ''}`}
          onClick={() => setUploadedImage('uploaded')}
        >
          {uploadedImage ? (
            <CheckCircle2 className="w-12 h-12 text-blood-red mb-4" />
          ) : (
            <Upload className="w-12 h-12 text-gray-300 mb-4" />
          )}
          <h3 className="font-bold mb-2">Upload Cargo X-ray Image</h3>
          <p className="text-xs text-gray-400">Supporting PIDray/CargoXray datasets</p>
          {uploadedImage && <span className="mt-4 text-xs font-bold text-blood-red uppercase">File Ready</span>}
        </div>

        {/* Upload Box 2 */}
        <div 
          className={`border-dashed-custom p-12 flex flex-col items-center justify-center text-center transition-all cursor-pointer hover:bg-gray-50 ${uploadedPdf ? 'border-blood-red bg-red-50' : ''}`}
          onClick={() => setUploadedPdf('uploaded')}
        >
          {uploadedPdf ? (
            <CheckCircle2 className="w-12 h-12 text-blood-red mb-4" />
          ) : (
            <FileText className="w-12 h-12 text-gray-300 mb-4" />
          )}
          <h3 className="font-bold mb-2">Upload Declaration PDF</h3>
          <p className="text-xs text-gray-400">Detect mismatches between declared and visible features</p>
          {uploadedPdf && <span className="mt-4 text-xs font-bold text-blood-red uppercase">Document Ready</span>}
        </div>
      </div>

      <div className="flex justify-center">
        <button 
          onClick={onVerify}
          disabled={isProcessing}
          className="bg-blood-gradient text-white px-12 py-4 rounded-sm font-bold uppercase tracking-widest hover:shadow-lg transition-all disabled:opacity-50"
        >
          Verify Shipment
        </button>
      </div>

      {/* Processing Overlay */}
      <AnimatePresence>
        {isProcessing && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-white/95 z-[100] flex flex-col items-center justify-center p-6"
          >
            <div className="w-full max-w-md">
              <div className="flex items-center gap-4 mb-8">
                <RefreshCw className="w-8 h-8 text-blood-red animate-spin" />
                <h2 className="text-2xl font-bold uppercase tracking-tighter">Analyzing Cargo...</h2>
              </div>
              
              <div className="space-y-6">
                {PROCESSING_STEPS.map((step, i) => (
                  <div key={i} className="flex items-center gap-3">
                    <div className={`w-2 h-2 rounded-full ${i <= processStep ? 'bg-blood-red' : 'bg-gray-200'}`} />
                    <p className={`text-sm font-medium transition-all ${i === processStep ? 'text-black scale-105' : i < processStep ? 'text-gray-400' : 'text-gray-200'}`}>
                      {step}
                    </p>
                  </div>
                ))}
              </div>

              <div className="mt-12 h-1 bg-gray-100 w-full overflow-hidden">
                <motion.div 
                  className="h-full bg-blood-gradient"
                  initial={{ width: 0 }}
                  animate={{ width: `${((processStep + 1) / PROCESSING_STEPS.length) * 100}%` }}
                />
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}

function ResultsPage({ result, onNewScan }: { result: ScanResult; onNewScan: () => void }) {
  return (
    <motion.div 
      initial={{ opacity: 0 }} 
      animate={{ opacity: 1 }} 
      exit={{ opacity: 0 }}
      className="max-w-7xl mx-auto px-6 py-12"
    >
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-10 pb-6 border-b border-gray-100">
        <div>
          <h2 className="text-3xl uppercase tracking-tighter">Analyst Dashboard</h2>
          <p className="text-sm text-gray-500">Inspection ID: <span className="font-mono">CIIBS-2026-0325-X9</span></p>
        </div>
        <div className="flex items-center gap-3 bg-red-50 border border-red-100 px-6 py-3">
          <AlertTriangle className="text-blood-red w-6 h-6" />
          <span className="text-2xl font-bold text-blood-red">{result.riskScore}% CRITICAL</span>
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-8 mb-12">
        {/* Visual Container */}
        <div className="lg:col-span-2 space-y-6">
          <div className="relative border-4 border-blood-red overflow-hidden group">
            <img 
              src={result.imageUrl} 
              alt="Cargo Scan" 
              className="w-full h-auto grayscale contrast-125"
              referrerPolicy="no-referrer"
            />
            {/* Simulated Bounding Boxes */}
            <div className="absolute top-[20%] left-[15%] w-[12%] h-[15%] border-4 border-blood-red animate-pulse-red" />
            <div className="absolute top-[45%] left-[40%] w-[25%] h-[30%] border-4 border-blood-red animate-pulse-red" />
            <div className="absolute top-[10%] right-[10%] w-[8%] h-[10%] border-4 border-blood-red animate-pulse-red" />
            
            <div className="absolute bottom-4 left-4 bg-blood-red text-white text-[10px] px-2 py-1 font-bold uppercase">
              Live AI Overlay Active
            </div>
          </div>
          
          <div className="bg-white border border-gray-100 p-8">
            <h3 className="text-lg font-bold uppercase mb-4 flex items-center gap-2">
              <Activity className="w-5 h-5 text-blood-red" />
              Analyst Insight
            </h3>
            <p className="text-charcoal leading-relaxed opacity-90">
              {result.insight}
            </p>
          </div>
        </div>

        {/* Sidebar Metrics */}
        <div className="space-y-6">
          <div className="bg-white border border-gray-100 p-6">
            <h3 className="text-sm font-bold uppercase tracking-widest text-gray-400 mb-6">Detection List</h3>
            <ul className="space-y-4">
              {result.detections.map((item, i) => (
                <li key={i} className="flex items-start gap-3 p-3 bg-gray-50 border-l-4 border-blood-red">
                  <AlertTriangle className="w-4 h-4 text-blood-red mt-0.5 flex-shrink-0" />
                  <span className="text-sm font-bold">{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="bg-charcoal text-white p-6">
            <h3 className="text-sm font-bold uppercase tracking-widest text-white opacity-50 mb-4">Shipment Metadata</h3>
            <div className="space-y-3 text-xs font-mono">
              <div className="flex justify-between">
                <span className="opacity-50">Origin:</span>
                <span>Port of Singapore</span>
              </div>
              <div className="flex justify-between">
                <span className="opacity-50">Carrier:</span>
                <span>Global Logistics Corp</span>
              </div>
              <div className="flex justify-between">
                <span className="opacity-50">Declared:</span>
                <span>Textile Machinery</span>
              </div>
              <div className="flex justify-between">
                <span className="opacity-50">Weight:</span>
                <span>12,450 KG</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Action Footer */}
      <div className="flex flex-wrap gap-4 pt-8 border-t border-gray-100">
        <button 
          onClick={onNewScan}
          className="flex items-center gap-2 border-2 border-blood-red text-blood-red px-8 py-3 font-bold uppercase tracking-widest hover:bg-blood-red hover:text-white transition-all"
        >
          <RefreshCw className="w-4 h-4" /> New Inspection
        </button>
        <button className="flex items-center gap-2 bg-blood-gradient text-white px-8 py-3 font-bold uppercase tracking-widest hover:shadow-lg transition-all">
          <Download className="w-4 h-4" /> Download Security Report
        </button>
      </div>
    </motion.div>
  );
}
