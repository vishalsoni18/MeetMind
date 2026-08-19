import { useState, useCallback, useRef } from 'react'
import { Upload, FileAudio, X, AlertCircle, CheckCircle } from 'lucide-react'

const SUPPORTED_FORMATS = ['.mp3', '.wav', '.m4a', '.webm', '.ogg', '.flac']
const MAX_SIZE_MB = 50

function formatBytes(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`
}

function validateFile(file) {
  const ext = '.' + file.name.split('.').pop().toLowerCase()
  if (!SUPPORTED_FORMATS.includes(ext)) {
    return `Unsupported format "${ext}". Supported: ${SUPPORTED_FORMATS.join(', ')}`
  }
  if (file.size === 0) {
    return 'The selected file is empty.'
  }
  if (file.size > MAX_SIZE_MB * 1024 * 1024) {
    return `File too large (${formatBytes(file.size)}). Maximum is ${MAX_SIZE_MB} MB.`
  }
  return null
}

/**
 * Drag-and-drop + browse audio uploader component.
 *
 * Props:
 *   onFileSelect(file) — called when a valid file is selected
 *   disabled           — disable while processing
 */
export default function AudioUploader({ onFileSelect, disabled = false }) {
  const [dragOver, setDragOver] = useState(false)
  const [selectedFile, setSelectedFile] = useState(null)
  const [validationError, setValidationError] = useState(null)
  const inputRef = useRef(null)

  const handleFile = useCallback((file) => {
    if (!file) return
    const error = validateFile(file)
    if (error) {
      setValidationError(error)
      setSelectedFile(null)
      onFileSelect(null)
      return
    }
    setValidationError(null)
    setSelectedFile(file)
    onFileSelect(file)
  }, [onFileSelect])

  const onDrop = useCallback((e) => {
    e.preventDefault()
    setDragOver(false)
    if (disabled) return
    const file = e.dataTransfer.files[0]
    handleFile(file)
  }, [disabled, handleFile])

  const onDragOver = (e) => { e.preventDefault(); if (!disabled) setDragOver(true) }
  const onDragLeave = () => setDragOver(false)
  const onInputChange = (e) => handleFile(e.target.files[0])

  const clearFile = (e) => {
    e.stopPropagation()
    setSelectedFile(null)
    setValidationError(null)
    onFileSelect(null)
    if (inputRef.current) inputRef.current.value = ''
  }

  return (
    <div className="w-full">
      {/* Drop zone */}
      <div
        id="audio-drop-zone"
        role="button"
        tabIndex={disabled ? -1 : 0}
        aria-label="Upload audio file"
        onClick={() => !disabled && !selectedFile && inputRef.current?.click()}
        onKeyDown={(e) => e.key === 'Enter' && !disabled && !selectedFile && inputRef.current?.click()}
        onDrop={onDrop}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        className={`
          relative flex flex-col items-center justify-center
          min-h-[220px] rounded-2xl border-2 border-dashed
          transition-all duration-300 cursor-pointer select-none
          ${disabled
            ? 'border-surface-600 opacity-50 cursor-not-allowed'
            : dragOver
              ? 'border-brand-400 bg-brand-600/10 scale-[1.01] shadow-lg shadow-brand-600/20'
              : selectedFile
                ? 'border-emerald-500/60 bg-emerald-500/5'
                : 'border-surface-500 hover:border-brand-500 hover:bg-brand-600/5'
          }
        `}
      >
        {selectedFile ? (
          /* File selected state */
          <div className="flex flex-col items-center gap-4 px-6 py-8 animate-fade-in">
            <div className="relative">
              <div className="w-16 h-16 rounded-2xl bg-emerald-500/20 flex items-center justify-center">
                <FileAudio size={32} className="text-emerald-400" />
              </div>
              <div className="absolute -top-1 -right-1 w-6 h-6 rounded-full bg-emerald-500 flex items-center justify-center">
                <CheckCircle size={14} className="text-white" />
              </div>
            </div>
            <div className="text-center">
              <p className="font-semibold text-slate-100 text-sm truncate max-w-[280px]">{selectedFile.name}</p>
              <p className="text-slate-400 text-xs mt-1">{formatBytes(selectedFile.size)}</p>
            </div>
            {!disabled && (
              <button
                id="remove-audio-btn"
                onClick={clearFile}
                className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-red-400 transition-colors px-3 py-1.5 rounded-lg hover:bg-red-400/10"
              >
                <X size={13} />
                Remove file
              </button>
            )}
          </div>
        ) : (
          /* Empty state */
          <div className="flex flex-col items-center gap-4 px-6 py-10 text-center">
            <div className={`w-16 h-16 rounded-2xl flex items-center justify-center transition-colors duration-300 ${dragOver ? 'bg-brand-600/30' : 'bg-surface-700'}`}>
              <Upload size={28} className={`transition-colors duration-300 ${dragOver ? 'text-brand-300' : 'text-slate-400'}`} />
            </div>
            <div>
              <p className="text-slate-200 font-medium">
                {dragOver ? 'Drop your audio file here' : 'Drag & drop your meeting recording'}
              </p>
              <p className="text-slate-500 text-sm mt-1">or</p>
              <button
                id="browse-audio-btn"
                type="button"
                onClick={(e) => { e.stopPropagation(); inputRef.current?.click() }}
                className="mt-2 text-brand-400 hover:text-brand-300 text-sm font-medium underline underline-offset-2 transition-colors"
              >
                browse your computer
              </button>
            </div>
            <div className="flex flex-wrap justify-center gap-1.5 mt-1">
              {SUPPORTED_FORMATS.map(fmt => (
                <span key={fmt} className="text-xs bg-surface-700 text-slate-400 px-2 py-0.5 rounded-md font-mono">
                  {fmt}
                </span>
              ))}
              <span className="text-xs text-slate-500 px-2 py-0.5">up to {MAX_SIZE_MB} MB</span>
            </div>
          </div>
        )}

        <input
          ref={inputRef}
          id="audio-file-input"
          type="file"
          accept={SUPPORTED_FORMATS.join(',')}
          onChange={onInputChange}
          className="hidden"
          disabled={disabled}
        />
      </div>

      {/* Validation error */}
      {validationError && (
        <div className="mt-3 flex items-start gap-2 text-red-400 text-sm bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-3 animate-fade-in">
          <AlertCircle size={15} className="mt-0.5 shrink-0" />
          <span>{validationError}</span>
        </div>
      )}
    </div>
  )
}
