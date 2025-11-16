import { useEffect, useState } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

function ResumePage() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [enhancing, setEnhancing] = useState(false);
  const [enhancedUrl, setEnhancedUrl] = useState(null);
  const [style, setStyle] = useState('global');
  const [preview, setPreview] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [previewError, setPreviewError] = useState(null);
  const [highlightedSection, setHighlightedSection] = useState(null);
  // Workflow: 'upload' → 'reviewed' → 'enhancing' → 'enhanced'
  const [workflow, setWorkflow] = useState('upload');

  useEffect(
    () => () => {
      if (enhancedUrl) {
        URL.revokeObjectURL(enhancedUrl);
      }
    },
    [enhancedUrl]
  );

  const handleFileChange = (event) => {
    setFile(event.target.files?.[0]);
    if (enhancedUrl) {
      URL.revokeObjectURL(enhancedUrl);
      setEnhancedUrl(null);
    }
    setResult(null);
    setPreview(null);
    setPreviewError(null);
    setWorkflow('upload');
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!file) {
      setError('Select a resume file to analyze.');
      return;
    }
    setLoading(true);
    setError(null);
    setResult(null);
    setWorkflow('upload');
    try {
      const formData = new FormData();
      formData.append('file', file);
      const response = await apiClient.post('/resume/analyze', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResult(response.data);
      setWorkflow('reviewed');
    } catch (err) {
      setError(err.response?.data?.detail || 'Unable to analyze resume.');
      setWorkflow('upload');
    } finally {
      setLoading(false);
    }
  };

  const requestDesignPreview = async (skipFileCheck = false) => {
    if (!file && !skipFileCheck) {
      setPreviewError('Select a resume file to generate the design preview.');
      return;
    }
    setPreviewLoading(true);
    setPreviewError(null);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('style', style);
      const response = await apiClient.post(
        '/resume/design-preview',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
        }
      );
      setPreview(response.data);
    } catch (err) {
      setPreview(null);
      setPreviewError(
        err.response?.data?.detail || 'Unable to generate the design preview.'
      );
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleRequestEnhance = async () => {
    if (!file) {
      setError('Select a resume file before requesting enhancement.');
      return;
    }
    setPreviewLoading(true);
    setPreviewError(null);
    setWorkflow('enhancing');
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('style', style);
      const response = await apiClient.post(
        '/resume/design-preview',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
        }
      );
      setPreview(response.data);
      setWorkflow('enhanced');
    } catch (err) {
      setPreviewError(
        err.response?.data?.detail || 'Unable to generate enhanced preview.'
      );
      setWorkflow('reviewed');
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleDownloadPDF = async () => {
    if (!file) {
      setError('Select a resume file before generating the enhanced PDF.');
      return;
    }
    setEnhancing(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('style', style);
      const response = await apiClient.post('/resume/enhance', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        responseType: 'blob',
      });
      if (enhancedUrl) {
        URL.revokeObjectURL(enhancedUrl);
      }
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = URL.createObjectURL(blob);
      setEnhancedUrl(url);
      const stem = (file.name || 'resume').replace(/\.[^/.]+$/, '');
      const link = document.createElement('a');
      link.href = url;
      link.download = `${stem}-enhanced.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Unable to generate enhanced resume.'
      );
    } finally {
      setEnhancing(false);
    }
  };

  const previewChanges = preview?.changes || [];

  // Tag sections in the preview after it renders
  useEffect(() => {
    if (!preview?.html) return;

    const tagSections = () => {
      const previewContainer = document.querySelector(
        '[data-preview-container]'
      );
      if (!previewContainer) return;

      const sectionKeywords = {
        experience: [
          'experience',
          'work',
          'employment',
          'professional experience',
        ],
        education: ['education', 'academic', 'qualifications'],
        skills: ['skills', 'technical', 'competencies', 'expertise'],
        summary: ['summary', 'profile', 'objective', 'about'],
        projects: ['projects', 'portfolio'],
        certifications: ['certifications', 'certificates', 'licenses'],
      };

      const headings = previewContainer.querySelectorAll(
        'h1, h2, h3, h4, h5, h6, strong'
      );

      headings.forEach((heading) => {
        const text = heading.textContent.toLowerCase().trim();

        for (const [key, keywords] of Object.entries(sectionKeywords)) {
          if (keywords.some((kw) => text.includes(kw))) {
            let container = heading.parentElement;
            while (container && container !== previewContainer) {
              if (
                ['DIV', 'SECTION', 'ARTICLE', 'UL', 'OL'].includes(
                  container.tagName
                )
              ) {
                break;
              }
              container = container.parentElement;
            }

            if (container && !container.hasAttribute('data-section')) {
              container.setAttribute('data-section', key);
              container.classList.add('resume-section');
            }
            break;
          }
        }
      });

      // Add hover listeners to tagged sections
      const taggedSections =
        previewContainer.querySelectorAll('[data-section]');
      const changes = preview?.changes || [];

      taggedSections.forEach((section) => {
        const sectionKey = section.getAttribute('data-section');

        section.addEventListener('mouseenter', function onMouseEnter() {
          const matchingChange = changes.find((change) => {
            const changeName = change.section.toLowerCase();
            return (
              changeName.includes(sectionKey) || sectionKey.includes(changeName)
            );
          });
          if (matchingChange) {
            setHighlightedSection(matchingChange.section);
            section.classList.add('highlighted');
          }
        });

        section.addEventListener('mouseleave', function onMouseLeave() {
          setHighlightedSection(null);
          section.classList.remove('highlighted');
        });
      });
    };

    // Wait for DOM to be ready
    const timeoutId = setTimeout(tagSections, 300);

    return () => {
      clearTimeout(timeoutId);
      // Clean up event listeners
      const previewContainer = document.querySelector(
        '[data-preview-container]'
      );
      if (previewContainer) {
        const sections = previewContainer.querySelectorAll('[data-section]');
        sections.forEach((section) => {
          section.replaceWith(section.cloneNode(true));
        });
      }
    };
  }, [preview]);

  // Map section names to keywords for highlighting
  const mapSectionToKeyword = (sectionName) => {
    const name = sectionName.toLowerCase();
    if (
      name.includes('experience') ||
      name.includes('work') ||
      name.includes('employment')
    )
      return 'experience';
    if (name.includes('education') || name.includes('academic'))
      return 'education';
    if (name.includes('skill')) return 'skills';
    if (
      name.includes('summary') ||
      name.includes('profile') ||
      name.includes('objective')
    )
      return 'summary';
    if (name.includes('project')) return 'projects';
    if (name.includes('certif')) return 'certifications';
    return name.replace(/\s+/g, '-').toLowerCase();
  };

  // Highlight section in preview when hovering sidebar
  const handleSectionHover = (sectionName) => {
    setHighlightedSection(sectionName);

    const previewContainer = document.querySelector('[data-preview-container]');
    if (!previewContainer) return;

    const sectionKey = mapSectionToKeyword(sectionName);

    // Remove previous highlights
    previewContainer.querySelectorAll('.highlighted').forEach((el) => {
      el.classList.remove('highlighted');
    });

    // Add new highlight
    const sections = previewContainer.querySelectorAll('[data-section]');
    sections.forEach((section) => {
      const dataSection = section.getAttribute('data-section');
      if (
        dataSection === sectionKey ||
        sectionKey.includes(dataSection) ||
        dataSection.includes(sectionKey)
      ) {
        section.classList.add('highlighted');
        section.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  };

  const handleSectionLeave = () => {
    setHighlightedSection(null);

    const previewContainer = document.querySelector('[data-preview-container]');
    if (!previewContainer) return;

    previewContainer.querySelectorAll('.highlighted').forEach((el) => {
      el.classList.remove('highlighted');
    });
  };

  return (
    <div className="page-shell space-y-6">
      {/* Hero Section */}
      <div className="glass-card p-8 text-center border border-blue-500/20">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-3">
          AI Resume Reviewer
        </h1>
        <p className="text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
          Upload your resume to get instant AI-powered analysis, professional
          design preview, and download an enhanced PDF
        </p>
      </div>

      {/* Upload Section */}
      <form
        onSubmit={handleSubmit}
        className="glass-card flex flex-col gap-6 p-8"
      >
        <div className="flex flex-col gap-4">
          <input
            type="file"
            accept=".pdf,.docx,.txt"
            onChange={handleFileChange}
            className="hidden"
            id="resume-upload"
          />
          <label
            htmlFor="resume-upload"
            className="group relative flex cursor-pointer flex-col items-center gap-4 rounded-xl border-2 border-dashed border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/50 p-12 transition-all hover:border-blue-500 hover:bg-blue-50 dark:hover:bg-blue-950/20"
          >
            <div className="w-16 h-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center group-hover:scale-110 transition-transform">
              <svg
                className="w-8 h-8 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                />
              </svg>
            </div>
            <div className="text-center">
              <span className="block text-lg font-semibold text-slate-900 dark:text-white group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
                {file ? 'Change File' : 'Upload Your Resume'}
              </span>
              <span className="block mt-1 text-sm text-slate-500 dark:text-slate-400">
                PDF, DOCX, or TXT · Max 2MB
              </span>
            </div>
          </label>
          {file && (
            <div className="flex items-center gap-3 rounded-lg border border-green-200 dark:border-green-800 bg-green-50 dark:bg-green-950/30 px-4 py-3">
              <svg
                className="w-5 h-5 text-green-600 dark:text-green-400 flex-shrink-0"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-slate-900 dark:text-white truncate">
                  {file.name}
                </p>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  {(file.size / 1024).toFixed(1)} KB
                </p>
              </div>
              <button
                type="button"
                onClick={() => setFile(null)}
                className="text-slate-400 hover:text-red-600 dark:hover:text-red-400 transition-colors"
              >
                <svg
                  className="w-5 h-5"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M6 18L18 6M6 6l12 12"
                  />
                </svg>
              </button>
            </div>
          )}
        </div>

        <div className="space-y-3">
          <label className="block text-sm font-medium text-slate-900 dark:text-white">
            Select Resume Style
          </label>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            {[
              { value: 'global', label: 'Global Modern', icon: '🌍' },
              { value: 'us_tech', label: 'US Tech', icon: '💻' },
              { value: 'eu_classic', label: 'EU Classic', icon: '📋' },
              { value: 'apac_grad', label: 'APAC Graduate', icon: '🎓' },
              { value: 'creative', label: 'Creative', icon: '🎨' },
            ].map((styleOption) => (
              <button
                key={styleOption.value}
                type="button"
                onClick={() => setStyle(styleOption.value)}
                disabled={loading || enhancing || previewLoading}
                className={`p-4 rounded-lg border-2 transition-all ${
                  style === styleOption.value
                    ? 'border-blue-500 bg-blue-50 dark:bg-blue-950/30'
                    : 'border-slate-200 dark:border-slate-700 hover:border-blue-300 dark:hover:border-blue-700'
                } disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                <div className="text-2xl mb-1">{styleOption.icon}</div>
                <div className="text-xs font-medium text-slate-900 dark:text-white">
                  {styleOption.label}
                </div>
              </button>
            ))}
          </div>
        </div>

        {file && (
          <div className="flex flex-col gap-4">
            {/* Workflow Progress Bar */}
            <div className="flex items-center justify-between px-4 py-3 rounded-lg bg-slate-100 dark:bg-slate-800">
              <div className="flex items-center gap-2">
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center font-bold text-sm ${
                    workflow === 'upload'
                      ? 'bg-blue-500 text-white'
                      : 'bg-green-500 text-white'
                  }`}
                >
                  {workflow === 'upload' ? '1' : '✓'}
                </div>
                <span className="text-sm font-medium text-slate-900 dark:text-white">
                  Review
                </span>
              </div>
              <div
                className={`h-1 flex-1 mx-3 rounded ${
                  workflow === 'reviewed' ||
                  workflow === 'enhancing' ||
                  workflow === 'enhanced'
                    ? 'bg-green-500'
                    : 'bg-slate-300 dark:bg-slate-600'
                }`}
              ></div>
              <div className="flex items-center gap-2">
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center font-bold text-sm ${
                    workflow === 'upload'
                      ? 'bg-slate-300 dark:bg-slate-700 text-slate-600'
                      : workflow === 'reviewed'
                        ? 'bg-blue-500 text-white'
                        : workflow === 'enhancing'
                          ? 'bg-blue-500 text-white'
                          : 'bg-green-500 text-white'
                  }`}
                >
                  {workflow === 'enhanced' ? '✓' : '2'}
                </div>
                <span className="text-sm font-medium text-slate-900 dark:text-white">
                  Enhance
                </span>
              </div>
              <div
                className={`h-1 flex-1 mx-3 rounded ${
                  workflow === 'enhanced' && enhancedUrl
                    ? 'bg-green-500'
                    : 'bg-slate-300 dark:bg-slate-600'
                }`}
              ></div>
              <div className="flex items-center gap-2">
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center font-bold text-sm ${
                    workflow === 'enhanced' && enhancedUrl
                      ? 'bg-green-500 text-white'
                      : 'bg-slate-300 dark:bg-slate-700 text-slate-600'
                  }`}
                >
                  {workflow === 'enhanced' && enhancedUrl ? '✓' : '3'}
                </div>
                <span className="text-sm font-medium text-slate-900 dark:text-white">
                  Download
                </span>
              </div>
            </div>

            {/* Action Buttons Based on Workflow State */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Step 1: Review Button */}
              {workflow === 'upload' && (
                <button
                  type="submit"
                  className="md:col-span-2 flex items-center justify-center gap-2 px-6 py-4 rounded-lg bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl"
                  disabled={loading}
                >
                  {loading ? (
                    <LoadingSpinner message="Analyzing" />
                  ) : (
                    <>
                      <svg
                        className="w-5 h-5"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
                        />
                      </svg>
                      Step 1: Review My Resume
                    </>
                  )}
                </button>
              )}

              {/* Step 2: Enhance Button */}
              {workflow === 'reviewed' && (
                <button
                  type="button"
                  className="md:col-span-2 flex items-center justify-center gap-2 px-6 py-4 rounded-lg bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold hover:from-purple-700 hover:to-pink-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl"
                  onClick={handleRequestEnhance}
                  disabled={previewLoading}
                >
                  {previewLoading ? (
                    <LoadingSpinner message="Enhancing" />
                  ) : (
                    <>
                      <svg
                        className="w-5 h-5"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M13 10V3L4 14h7v7l9-11h-7z"
                        />
                      </svg>
                      Step 2: Enhance My Resume
                    </>
                  )}
                </button>
              )}

              {/* Step 3: Download Button */}
              {workflow === 'enhanced' && (
                <>
                  <button
                    type="button"
                    className="flex items-center justify-center gap-2 px-6 py-4 rounded-lg bg-gradient-to-r from-green-600 to-emerald-600 text-white font-semibold hover:from-green-700 hover:to-emerald-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl"
                    onClick={handleDownloadPDF}
                    disabled={enhancing}
                  >
                    {enhancing ? (
                      <LoadingSpinner message="Preparing PDF" />
                    ) : (
                      <>
                        <svg
                          className="w-5 h-5"
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"
                          />
                        </svg>
                        Step 3: Download Enhanced PDF
                      </>
                    )}
                  </button>
                  <button
                    type="button"
                    className="flex items-center justify-center gap-2 px-6 py-4 rounded-lg border-2 border-slate-300 dark:border-slate-700 text-slate-900 dark:text-white font-semibold hover:border-blue-500 hover:bg-blue-50 dark:hover:bg-blue-950/20 transition-all"
                    onClick={() => {
                      setWorkflow('upload');
                      setResult(null);
                      setPreview(null);
                      setFile(null);
                    }}
                  >
                    <svg
                      className="w-5 h-5"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                      />
                    </svg>
                    Start Over
                  </button>
                </>
              )}
            </div>
          </div>
        )}

        {enhancedUrl && !enhancing && (
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Enhanced PDF ready. If the download did not start,{' '}
            <a
              href={enhancedUrl}
              download={`${(file?.name || 'resume').replace(/\.[^/.]+$/, '')}-enhanced.pdf`}
              className="text-sky-600 underline dark:text-sky-300"
            >
              click to download
            </a>
            .
          </p>
        )}

        {previewError && (
          <Notification
            type="error"
            message={previewError}
            onDismiss={() => setPreviewError(null)}
          />
        )}
      </form>

      {/* Interactive Design Preview - Only show when preview exists */}
      {(preview || previewLoading) && (
        <div className="glass-card flex flex-col gap-6 p-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-bold text-slate-900 dark:text-white">
                Interactive Design Preview
              </h2>
              <div className="flex flex-col sm:flex-row items-start sm:items-center gap-2 mt-2">
                <span className="inline-flex items-center gap-1.5 text-xs text-slate-600 dark:text-slate-400 bg-blue-100 dark:bg-blue-900/30 px-3 py-1.5 rounded-full">
                  <svg
                    className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400 animate-pulse"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M8 7h12m0 0l-4-4m4 4l-4 4m0 6H4m0 0l4 4m-4-4l4-4"
                    />
                  </svg>
                  Hover on preview ↔ sidebar for bi-directional highlighting
                </span>
              </div>
            </div>
            {preview?.style_label && (
              <span className="rounded-full bg-gradient-to-r from-blue-500 to-purple-600 px-4 py-2 text-sm font-semibold text-white shadow-lg">
                {preview.style_label}
              </span>
            )}
          </div>

          <div className="flex flex-col gap-6 lg:flex-row">
            <div className="relative flex-1 rounded-xl border-2 border-slate-200 dark:border-slate-700 bg-white shadow-xl dark:bg-slate-900/60 max-h-[800px]">
              {previewLoading && (
                <div className="absolute inset-0 z-10 flex flex-col items-center justify-center bg-white/90 dark:bg-slate-900/90 backdrop-blur-sm">
                  <LoadingSpinner message="Rendering preview" />
                  <p className="mt-4 text-sm text-slate-600 dark:text-slate-400">
                    Creating your interactive resume preview...
                  </p>
                </div>
              )}
              {preview && (
                <>
                  <div className="absolute top-4 right-4 z-10 flex gap-2">
                    <button
                      onClick={() => setPreview(null)}
                      className="px-3 py-1 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs font-medium text-slate-600 dark:text-slate-400 hover:text-red-600 dark:hover:text-red-400 transition-colors shadow-lg"
                    >
                      Clear Preview
                    </button>
                  </div>
                  <div
                    data-preview-container
                    className="w-full overflow-y-auto p-6 resume-preview max-h-[800px]"
                    dangerouslySetInnerHTML={{
                      __html: `
                        <style>
                          ${preview.css}
                          
                          .resume-section {
                            transition: all 0.3s ease;
                            padding: 12px;
                            border-radius: 8px;
                            margin: 8px 0;
                            cursor: pointer;
                          }
                          
                          .resume-section:hover {
                            background-color: rgba(59, 130, 246, 0.08);
                            box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
                          }
                          
                          .resume-section.highlighted {
                            background-color: rgba(59, 130, 246, 0.15) !important;
                            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.4) !important;
                            transform: scale(1.02);
                          }
                          
                          /* Fix bullet points */
                          ul { list-style-type: disc; padding-left: 20px; }
                          ol { list-style-type: decimal; padding-left: 20px; }
                          li { margin: 5px 0; }
                          ul li::marker { color: #3b82f6; }
                          
                          /* Typography hover effects */
                          h1, h2, h3 { cursor: pointer; transition: color 0.2s; }
                          h1:hover, h2:hover, h3:hover { color: #3b82f6; }
                          p:hover { background-color: rgba(59, 130, 246, 0.05); border-radius: 4px; padding: 4px; }
                          a { color: #3b82f6; text-decoration: none; }
                          a:hover { text-decoration: underline; }
                        </style>
                        ${preview.html}
                      `,
                    }}
                  />
                </>
              )}
            </div>

            <aside className="flex w-full lg:w-96 flex-col gap-4">
              {preview ? (
                <>
                  <div className="rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-5">
                    <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-3">
                      📝 Change Summary
                    </h3>
                    <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
                      {preview.change_summary}
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-5">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold text-slate-900 dark:text-white">
                        🔍 Section Changes
                      </h3>
                      <span className="text-xs text-slate-500 dark:text-slate-400 bg-blue-100 dark:bg-blue-900/30 px-2 py-1 rounded-full animate-pulse">
                        Interactive
                      </span>
                    </div>
                    <p className="text-xs text-slate-500 dark:text-slate-400 mb-4 italic leading-relaxed">
                      💡 <strong>Bi-directional interaction:</strong> Hover over
                      changes here to highlight them in the preview, or hover
                      over sections in the preview to highlight the matching
                      changes!
                    </p>
                    <div className="space-y-3 max-h-96 overflow-y-auto pr-2 custom-scrollbar">
                      {previewChanges.map((change, index) => (
                        <div
                          key={change.section}
                          onMouseEnter={() =>
                            handleSectionHover(change.section)
                          }
                          onMouseLeave={handleSectionLeave}
                          className={`group rounded-lg border-2 p-4 transition-all cursor-pointer ${
                            highlightedSection === change.section
                              ? 'border-blue-500 bg-blue-50 dark:bg-blue-950/30 shadow-xl scale-105'
                              : 'border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800/50 hover:border-blue-400 dark:hover:border-blue-600 hover:shadow-lg'
                          }`}
                        >
                          <div className="flex items-center gap-2 mb-2">
                            <span
                              className={`flex items-center justify-center w-7 h-7 rounded-full text-xs font-bold transition-all ${
                                highlightedSection === change.section
                                  ? 'bg-blue-500 text-white scale-110'
                                  : 'bg-blue-100 dark:bg-blue-900 text-blue-600 dark:text-blue-400'
                              }`}
                            >
                              {index + 1}
                            </span>
                            <p
                              className={`text-sm font-semibold transition-colors flex-1 ${
                                highlightedSection === change.section
                                  ? 'text-blue-700 dark:text-blue-300'
                                  : 'text-slate-900 dark:text-white'
                              }`}
                            >
                              {change.section}
                            </p>
                            {highlightedSection === change.section && (
                              <div className="flex items-center gap-1.5 ml-auto">
                                <span className="relative flex h-2 w-2">
                                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                                  <span className="relative inline-flex rounded-full h-2 w-2 bg-blue-500"></span>
                                </span>
                                <svg
                                  className="w-4 h-4 text-blue-600 dark:text-blue-400"
                                  fill="none"
                                  stroke="currentColor"
                                  viewBox="0 0 24 24"
                                >
                                  <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
                                  />
                                  <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"
                                  />
                                </svg>
                              </div>
                            )}
                          </div>
                          <p className="text-xs text-slate-600 dark:text-slate-400 mb-3 italic leading-relaxed">
                            {change.reasoning}
                          </p>
                          {(change.before || change.after) && (
                            <div className="space-y-2 text-xs">
                              {change.before && (
                                <div className="rounded-md bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900 p-2.5">
                                  <span className="font-semibold text-red-700 dark:text-red-400">
                                    ❌ Before:{' '}
                                  </span>
                                  <span className="text-red-600 dark:text-red-300">
                                    {change.before}
                                  </span>
                                </div>
                              )}
                              {change.after && (
                                <div className="rounded-md bg-green-50 dark:bg-green-950/30 border border-green-200 dark:border-green-900 p-2.5">
                                  <span className="font-semibold text-green-700 dark:text-green-400">
                                    ✅ After:{' '}
                                  </span>
                                  <span className="text-green-600 dark:text-green-300">
                                    {change.after}
                                  </span>
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                </>
              ) : null}
            </aside>
          </div>
        </div>
      )}

      {error && (
        <Notification
          type="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}

      {loading && !result && (
        <div className="glass-card p-8">
          <div className="flex flex-col items-center gap-6 py-12">
            <div className="relative">
              <div className="w-20 h-20 rounded-full border-4 border-blue-200 dark:border-blue-900"></div>
              <div className="absolute inset-0 w-20 h-20 rounded-full border-4 border-t-blue-600 dark:border-t-blue-400 animate-spin"></div>
            </div>
            <div className="text-center">
              <h3 className="text-xl font-semibold text-slate-900 dark:text-white mb-2">
                Analyzing Your Resume
              </h3>
              <p className="text-slate-600 dark:text-slate-400">
                Our AI is reviewing your resume content, structure, and
                formatting...
              </p>
            </div>
            <div className="w-full max-w-md h-2 bg-slate-200 dark:bg-slate-800 rounded-full overflow-hidden">
              <div className="h-full bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 animate-pulse rounded-full"></div>
            </div>
          </div>
        </div>
      )}

      {/* Analysis Results - Only show when complete */}
      {result && (
        <section className="space-y-6">
          <div className="text-center py-4">
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-2">
              📊 Analysis Results
            </h2>
            <p className="text-slate-600 dark:text-slate-400">
              Here's what our AI found in your resume
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="glass-card p-8 hover:shadow-xl transition-shadow">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                  <svg
                    className="w-6 h-6 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M9 12l2 2 4-4M7.835 4.697a3.42 3.42 0 001.946-.806 3.42 3.42 0 014.438 0 3.42 3.42 0 001.946.806 3.42 3.42 0 013.138 3.138 3.42 3.42 0 00.806 1.946 3.42 3.42 0 010 4.438 3.42 3.42 0 00-.806 1.946 3.42 3.42 0 01-3.138 3.138 3.42 3.42 0 00-1.946.806 3.42 3.42 0 01-4.438 0 3.42 3.42 0 00-1.946-.806 3.42 3.42 0 01-3.138-3.138 3.42 3.42 0 00-.806-1.946 3.42 3.42 0 010-4.438 3.42 3.42 0 00.806-1.946 3.42 3.42 0 013.138-3.138z"
                    />
                  </svg>
                </div>
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                  Overall Score
                </h2>
              </div>
              <div className="relative pt-4">
                <div className="text-6xl font-black bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                  {Math.round(result.score * 100)}%
                </div>
                <p className="mt-3 text-sm text-slate-600 dark:text-slate-400">
                  {result.score >= 0.8
                    ? 'Excellent resume!'
                    : result.score >= 0.6
                      ? 'Good foundation, room to improve'
                      : 'Needs significant improvements'}
                </p>
              </div>
              <div className="mt-6">
                <p className="text-sm font-medium text-slate-700 dark:text-slate-300 mb-3">
                  Detected Skills:
                </p>
                <div className="flex flex-wrap gap-2">
                  {result.detected_skills.map((skill) => (
                    <span
                      key={skill}
                      className="px-3 py-1 rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 text-xs font-medium hover:bg-blue-200 dark:hover:bg-blue-900/50 transition-colors cursor-default"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="glass-card p-8 hover:shadow-xl transition-shadow">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center">
                  <svg
                    className="w-6 h-6 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M13 10V3L4 14h7v7l9-11h-7z"
                    />
                  </svg>
                </div>
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                  Improvement Tips
                </h2>
              </div>
              <ul className="mt-4 space-y-2">
                {result.improvement_tips.map((tip, index) => (
                  <li
                    key={tip}
                    className="flex items-start gap-3 p-3 rounded-lg bg-slate-50 dark:bg-slate-800/50 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
                  >
                    <span className="flex-shrink-0 w-6 h-6 rounded-full bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400 text-xs font-bold flex items-center justify-center mt-0.5">
                      {index + 1}
                    </span>
                    <span className="text-sm text-slate-700 dark:text-slate-300">
                      {tip}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="glass-card p-8 hover:shadow-xl transition-shadow">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-orange-500 to-red-600 flex items-center justify-center">
                  <svg
                    className="w-6 h-6 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
                    />
                  </svg>
                </div>
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                  Organization Tips
                </h2>
              </div>
              <ul className="mt-4 space-y-3">
                {result.organization_notes.map((note, index) => (
                  <li
                    key={note}
                    className="flex items-start gap-3 p-3 rounded-lg bg-orange-50 dark:bg-orange-950/20 hover:bg-orange-100 dark:hover:bg-orange-950/30 transition-colors"
                  >
                    <svg
                      className="w-5 h-5 text-orange-600 dark:text-orange-400 flex-shrink-0 mt-0.5"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M9 5l7 7-7 7"
                      />
                    </svg>
                    <span className="text-sm text-slate-700 dark:text-slate-300">
                      {note}
                    </span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="glass-card p-8 hover:shadow-xl transition-shadow">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-purple-500 to-pink-600 flex items-center justify-center">
                  <svg
                    className="w-6 h-6 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
                    />
                  </svg>
                </div>
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                  AI-Enhanced Summary
                </h2>
              </div>
              <div className="mt-4 p-4 rounded-lg bg-purple-50 dark:bg-purple-950/20 border-l-4 border-purple-500">
                <p className="text-sm leading-relaxed text-slate-700 dark:text-slate-300 italic">
                  "{result.rewritten_summary}"
                </p>
              </div>
              {result.extracted_text_excerpt && (
                <div className="mt-4 p-3 rounded-lg bg-slate-100 dark:bg-slate-800">
                  <p className="text-xs font-medium text-slate-600 dark:text-slate-400 mb-1">
                    Original Excerpt:
                  </p>
                  <p className="text-xs text-slate-500 dark:text-slate-500">
                    {result.extracted_text_excerpt.substring(0, 200)}
                    {result.extracted_text_excerpt.length > 200 ? '...' : ''}
                  </p>
                </div>
              )}
            </div>
          </div>

          {(result.notable_highlights?.length > 0 ||
            result.risk_flags?.length > 0) && (
            <div className="grid gap-6 md:grid-cols-2">
              {result.notable_highlights?.length > 0 && (
                <div className="glass-card p-8 border-2 border-green-500/30 hover:shadow-xl transition-shadow">
                  <div className="flex items-center gap-3 mb-4">
                    <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center">
                      <svg
                        className="w-6 h-6 text-white"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z"
                        />
                      </svg>
                    </div>
                    <h2 className="text-xl font-bold text-green-700 dark:text-green-300">
                      ⭐ Key Strengths
                    </h2>
                  </div>
                  <ul className="mt-4 space-y-3">
                    {(result.notable_highlights || []).map((item, index) => (
                      <li
                        key={item}
                        className="group flex items-start gap-3 p-4 rounded-lg border-2 border-green-200 dark:border-green-800 bg-green-50 dark:bg-green-950/30 hover:bg-green-100 dark:hover:bg-green-950/50 hover:border-green-400 dark:hover:border-green-600 transition-all cursor-default"
                      >
                        <span className="flex-shrink-0 w-6 h-6 rounded-full bg-green-500 text-white text-xs font-bold flex items-center justify-center mt-0.5">
                          ✓
                        </span>
                        <span className="text-sm font-medium text-green-800 dark:text-green-200 group-hover:text-green-900 dark:group-hover:text-green-100">
                          {item}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {result.risk_flags?.length > 0 && (
                <div className="glass-card p-8 border-2 border-red-500/30 hover:shadow-xl transition-shadow">
                  <div className="flex items-center gap-3 mb-4">
                    <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-red-500 to-rose-600 flex items-center justify-center">
                      <svg
                        className="w-6 h-6 text-white"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                        />
                      </svg>
                    </div>
                    <h2 className="text-xl font-bold text-red-700 dark:text-red-300">
                      ⚠️ Areas to Address
                    </h2>
                  </div>
                  <ul className="mt-4 space-y-3">
                    {(result.risk_flags || []).map((flag, index) => (
                      <li
                        key={flag}
                        className="group flex items-start gap-3 p-4 rounded-lg border-2 border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-950/30 hover:bg-red-100 dark:hover:bg-red-950/50 hover:border-red-400 dark:hover:border-red-600 transition-all cursor-default"
                      >
                        <span className="flex-shrink-0 w-6 h-6 rounded-full bg-red-500 text-white text-xs font-bold flex items-center justify-center mt-0.5">
                          !
                        </span>
                        <span className="text-sm font-medium text-red-800 dark:text-red-200 group-hover:text-red-900 dark:group-hover:text-red-100">
                          {flag}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </section>
      )}
    </div>
  );
}

export default ResumePage;
