import React, { useState, useCallback, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import { toast } from 'react-toastify';
import { FiUploadCloud, FiImage, FiX, FiCamera, FiDroplet, FiVideo, FiVideoOff } from 'react-icons/fi';
import { predictionService } from '../services/api';
import './Scan.css';

const DISEASE_INFO = {
  healthy: { icon: '🌿', color: '#16a34a' },
  bacteria: { icon: '🦠', color: '#dc2626' },
  fungi: { icon: '🍄', color: '#9333ea' },
  virus: { icon: '🧬', color: '#ea580c' },
  pests: { icon: '🐛', color: '#ca8a04' },
};

const SEVERITY_LABELS = {
  none: { label: 'Healthy', color: '#16a34a' },
  low: { label: 'Low Risk', color: '#ca8a04' },
  medium: { label: 'Medium Risk', color: '#ea580c' },
  high: { label: 'High Risk', color: '#dc2626' },
};

function Scan() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [scanType, setScanType] = useState('disease');
  const [inputMode, setInputMode] = useState('upload'); // upload | camera
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [cameraActive, setCameraActive] = useState(false);
  const [cameraReady, setCameraReady] = useState(false);
  const [cameraError, setCameraError] = useState(null);
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const canvasRef = useRef(null);
  const navigate = useNavigate();

  // Stop camera on unmount
  useEffect(() => {
    return () => stopCamera();
  }, []);

  // Callback ref: fires when the <video> element mounts/unmounts in the DOM
  const videoCallbackRef = useCallback((node) => {
    videoRef.current = node;
    if (node && streamRef.current) {
      node.srcObject = streamRef.current;
      node.onloadedmetadata = () => {
        setCameraReady(true);
        node.play().catch(() => {});
      };
      // Also try playing directly in case metadata already loaded
      node.play().catch(() => {});
    }
  }, []);

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
      videoRef.current.onloadedmetadata = null;
    }
    setCameraActive(false);
    setCameraReady(false);
    setCameraError(null);
  };

  const startCamera = async () => {
    setCameraError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } },
      });
      streamRef.current = stream;
      setCameraActive(true);
    } catch (err) {
      setCameraError('Camera access denied or not available. Please allow camera permissions.');
      toast.error('Could not access camera');
    }
  };

  const capturePhoto = () => {
    if (!videoRef.current || !canvasRef.current || !cameraReady) {
      toast.error('Camera is not ready yet. Please wait a moment.');
      return;
    }
    const video = videoRef.current;
    if (video.videoWidth === 0 || video.videoHeight === 0 || video.readyState < 2) {
      toast.error('Camera feed not loaded yet. Please wait.');
      return;
    }
    const canvas = canvasRef.current;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    // Check if the captured frame is all black (camera not ready)
    const sample = ctx.getImageData(0, 0, Math.min(canvas.width, 50), Math.min(canvas.height, 50));
    const pixels = sample.data;
    let nonBlack = 0;
    for (let i = 0; i < pixels.length; i += 4) {
      if (pixels[i] > 10 || pixels[i + 1] > 10 || pixels[i + 2] > 10) {
        nonBlack++;
        break;
      }
    }
    if (nonBlack === 0) {
      toast.error('Camera frame is black. Please wait for the camera to fully load, then try again.');
      return;
    }

    canvas.toBlob((blob) => {
      if (blob) {
        const captured = new File([blob], `capture_${Date.now()}.jpg`, { type: 'image/jpeg' });
        setFile(captured);
        setPreview(URL.createObjectURL(blob));
        setResult(null);
        stopCamera();
      }
    }, 'image/jpeg', 0.92);
  };

  const handleModeSwitch = (mode) => {
    if (mode === inputMode) return;
    if (mode === 'upload') stopCamera();
    clearImage();
    setInputMode(mode);
  };

  const onDrop = useCallback((acceptedFiles) => {
    const f = acceptedFiles[0];
    if (f) {
      if (f.size > 10 * 1024 * 1024) {
        toast.error('File too large. Maximum 10MB.');
        return;
      }
      setFile(f);
      setPreview(URL.createObjectURL(f));
      setResult(null);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpeg', '.jpg', '.png', '.webp'] },
    maxFiles: 1,
  });

  const clearImage = () => {
    if (preview) URL.revokeObjectURL(preview);
    setFile(null);
    setPreview(null);
    setResult(null);
  };

  const handleAnalyze = async () => {
    if (!file) {
      toast.error('Please upload an image first');
      return;
    }
    setLoading(true);
    try {
      let res;
      if (scanType === 'disease') {
        res = await predictionService.predictDisease(file);
      } else {
        res = await predictionService.predictCompound(file);
      }
      const data = res.data;
      setResult(data.result || data);
      toast.success('Analysis complete!');
    } catch (err) {
      const errData = err.response?.data;
      // Handle "not a leaf" rejection from backend
      if (errData?.status === 'rejected' && errData?.result) {
        setResult(errData.result);
        toast.warning(errData.error || 'This does not appear to be a plant leaf.');
      } else {
        toast.error(errData?.error || errData?.message || 'Analysis failed. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="scan-page fade-in">
      <div className="scan-container">
        {/* Scan type toggle */}
        <div className="scan-type-toggle">
          <button
            className={`scan-type-btn ${scanType === 'disease' ? 'active' : ''}`}
            onClick={() => setScanType('disease')}
          >
            <FiCamera /> Disease Detection
          </button>
          <button
            className={`scan-type-btn ${scanType === 'compound' ? 'active' : ''}`}
            onClick={() => setScanType('compound')}
          >
            <FiDroplet /> Compound Classification
          </button>
        </div>

        {/* Input mode toggle */}
        <div className="scan-input-toggle">
          <button
            className={`scan-input-btn ${inputMode === 'upload' ? 'active' : ''}`}
            onClick={() => handleModeSwitch('upload')}
          >
            <FiUploadCloud /> Upload Image
          </button>
          <button
            className={`scan-input-btn ${inputMode === 'camera' ? 'active' : ''}`}
            onClick={() => handleModeSwitch('camera')}
          >
            <FiVideo /> Live Camera
          </button>
        </div>

        {/* Upload area */}
        {inputMode === 'upload' && !preview ? (
          <div
            className={`scan-dropzone ${isDragActive ? 'scan-dropzone--active' : ''}`}
            {...getRootProps()}
          >
            <input {...getInputProps()} />
            <FiUploadCloud className="scan-dropzone-icon" />
            <p className="scan-dropzone-text">
              {isDragActive
                ? 'Drop your image here...'
                : 'Drag & drop a plant image, or click to browse'}
            </p>
            <span className="scan-dropzone-hint">JPG, PNG, WebP — Max 10MB</span>
          </div>
        ) : inputMode === 'camera' && !preview ? (
          <div className="scan-camera-area">
            {cameraError ? (
              <div className="scan-camera-error">
                <FiVideoOff className="scan-camera-error-icon" />
                <p>{cameraError}</p>
                <button className="btn btn-secondary" onClick={startCamera}>Try Again</button>
              </div>
            ) : !cameraActive ? (
              <div className="scan-camera-start">
                <FiCamera className="scan-camera-start-icon" />
                <p>Access your device camera to capture a plant image</p>
                <button className="btn btn-primary" onClick={startCamera}>
                  <FiVideo /> Start Camera
                </button>
              </div>
            ) : (
              <div className="scan-camera-live">
                <video ref={videoCallbackRef} autoPlay playsInline muted className="scan-camera-video" />
                <canvas ref={canvasRef} style={{ display: 'none' }} />
                {!cameraReady && (
                  <div className="scan-camera-loading">
                    <div className="spinner" style={{ width: '1.5rem', height: '1.5rem' }} />
                    <span>Starting camera...</span>
                  </div>
                )}
                <div className="scan-camera-controls">
                  <button
                    className="scan-capture-btn"
                    onClick={capturePhoto}
                    disabled={!cameraReady}
                    title={cameraReady ? 'Capture Photo' : 'Waiting for camera...'}
                  >
                    <FiCamera />
                  </button>
                  <button className="scan-stop-btn" onClick={stopCamera} title="Stop Camera">
                    <FiVideoOff />
                  </button>
                </div>
              </div>
            )}
          </div>
        ) : preview ? (
          <div className="scan-preview">
            <button className="scan-clear" onClick={clearImage}><FiX /></button>
            <img src={preview} alt="Plant preview" className="scan-image" />
            <div className="scan-file-info">
              <FiImage />
              <span>{file?.name}</span>
              <span className="scan-file-size">
                {(file?.size / 1024).toFixed(0)} KB
              </span>
            </div>
          </div>
        ) : null}

        {/* Analyze button */}
        <button
          className="btn btn-primary btn-lg scan-submit"
          onClick={handleAnalyze}
          disabled={!file || loading}
        >
          {loading ? (
            <>
              <span className="spinner" style={{ width: '1.25rem', height: '1.25rem' }} />
              Analyzing...
            </>
          ) : (
            <>Analyze {scanType === 'disease' ? 'Plant' : 'Compound'}</>
          )}
        </button>

        {/* Results preview */}
        {result && (() => {
          // Handle "Not a Leaf" case
          if (result.is_leaf === false) {
            return (
              <div className="scan-result card fade-in">
                <div className="scan-result-header" style={{ borderLeft: '4px solid #dc2626' }}>
                  <span className="scan-result-emoji">⚠️</span>
                  <div>
                    <h3 className="scan-result-title">Not a Plant Leaf</h3>
                    <span className="scan-result-severity" style={{ background: 'rgba(220,38,38,0.1)', color: '#dc2626' }}>
                      Invalid Image
                    </span>
                  </div>
                </div>
                <div className="scan-result-section">
                  <p style={{ color: 'var(--color-text-secondary)', lineHeight: 1.6, margin: '0.5rem 0' }}>
                    {result.message || 'The uploaded image does not appear to be a plant leaf. Please upload a clear image of a plant leaf for accurate disease detection.'}
                  </p>
                  <button className="btn btn-primary" onClick={clearImage} style={{ marginTop: '1rem' }}>
                    <FiCamera /> Try Another Image
                  </button>
                </div>
              </div>
            );
          }

          const diseaseName = result.disease || result.prediction || result.source || 'Unknown';
          const compoundName = result.classification || result.compound_type || 'Unknown';
          const cls = diseaseName.toLowerCase();
          const info = DISEASE_INFO[cls] || { icon: '🔬', color: '#64748b' };
          const sev = SEVERITY_LABELS[result.severity] || SEVERITY_LABELS.none;
          const confPct = result.confidence ? (result.confidence * 100).toFixed(1) : 0;

          return (
            <div className="scan-result card fade-in">
              {/* Header with icon */}
              <div className="scan-result-header" style={{ borderLeft: `4px solid ${info.color}` }}>
                <span className="scan-result-emoji">{info.icon}</span>
                <div>
                  <h3 className="scan-result-title">
                    {scanType === 'disease' ? diseaseName : `Compound Analysis: ${compoundName}`}
                  </h3>
                  <span className="scan-result-severity" style={{ background: `${sev.color}15`, color: sev.color }}>
                    {scanType === 'disease' ? sev.label : (result.source || 'Plant Source')}
                  </span>
                </div>
                <div className="scan-result-conf-badge" style={{ color: info.color }}>
                  {confPct}%
                </div>
              </div>

              {/* Confidence bar */}
              <div className="scan-result-confidence">
                <span>Confidence</span>
                <div className="scan-confidence-bar">
                  <div
                    className="scan-confidence-fill"
                    style={{ width: `${confPct}%`, background: info.color }}
                  />
                </div>
                <span className="scan-confidence-pct">{confPct}%</span>
              </div>

              {/* All predictions breakdown */}
              {result.all_predictions && (
                <div className="scan-result-section">
                  <h4>📊 Detection Breakdown</h4>
                  <div className="scan-predictions-list">
                    {Object.entries(result.all_predictions)
                      .sort(([, a], [, b]) => b - a)
                      .map(([name, prob]) => {
                        const ci = DISEASE_INFO[name.toLowerCase()] || { icon: '❓', color: '#64748b' };
                        return (
                          <div className="scan-pred-row" key={name}>
                            <span className="scan-pred-icon">{ci.icon}</span>
                            <span className="scan-pred-name">{name}</span>
                            <div className="scan-pred-bar">
                              <div
                                className="scan-pred-fill"
                                style={{ width: `${prob * 100}%`, background: ci.color }}
                              />
                            </div>
                            <span className="scan-pred-pct">{(prob * 100).toFixed(1)}%</span>
                          </div>
                        );
                      })}
                  </div>
                </div>
              )}

              {result.treatment && result.treatment.length > 0 && (
                <div className="scan-result-section">
                  <h4>💊 Treatment</h4>
                  <ul className="scan-treatment-list">
                    {result.treatment.map((t, i) => (
                      <li key={i} className="scan-treatment-item">
                        {typeof t === 'object' ? t.name : t}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {result.note && (
                <div className="scan-result-note">
                  <span>ℹ️</span> {result.note}
                </div>
              )}

              {result.compound_type && (
                <div className="scan-result-section">
                  <h4>Compound Type</h4>
                  <p>{result.compound_type}</p>
                </div>
              )}

              {result.top_compounds && result.top_compounds.length > 0 && (
                <div className="scan-result-section">
                  <h4>Likely Example Compounds</h4>
                  <ul>
                    {result.top_compounds.map((compound, i) => <li key={i}>{compound}</li>)}
                  </ul>
                </div>
              )}

              {result.potential_applications && (
                <div className="scan-result-section">
                  <h4>Potential Applications</h4>
                  <ul>
                    {result.potential_applications.map((a, i) => <li key={i}>{a}</li>)}
                  </ul>
                </div>
              )}
            </div>
          );
        })()}
      </div>
    </div>
  );
}

export default Scan;
