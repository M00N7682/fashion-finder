"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { Upload, X, Camera } from "lucide-react";

interface ImageUploadProps {
  onImageSelect: (file: File | null) => void;
  selectedImage: File | null;
}

export default function ImageUpload({ onImageSelect, selectedImage }: ImageUploadProps) {
  const [preview, setPreview] = useState<string | null>(null);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      const file = acceptedFiles[0];
      if (!file) return;
      onImageSelect(file);
      const reader = new FileReader();
      reader.onload = () => setPreview(reader.result as string);
      reader.readAsDataURL(file);
    },
    [onImageSelect]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/*": [".png", ".jpg", ".jpeg", ".webp"] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  });

  const handleRemove = (e: React.MouseEvent) => {
    e.stopPropagation();
    onImageSelect(null);
    setPreview(null);
  };

  if (preview) {
    return (
      <div className="relative rounded-xl overflow-hidden" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
        <div className="relative aspect-square max-h-[260px] flex items-center justify-center p-3">
          <img
            src={preview}
            alt="업로드된 이미지"
            className="max-w-full max-h-full object-contain rounded-lg img-loaded"
          />
          <button
            onClick={handleRemove}
            className="absolute top-2 right-2 w-6 h-6 flex items-center justify-center rounded-full bg-[var(--text-primary)] text-[var(--bg-card)] hover:scale-110 transition-transform"
          >
            <X className="w-3 h-3" />
          </button>
        </div>
        <div className="px-3 pb-2 text-[11px] truncate" style={{ color: "var(--text-muted)" }}>
          {selectedImage?.name}
        </div>
      </div>
    );
  }

  return (
    <div
      {...getRootProps()}
      className="flex flex-col items-center justify-center rounded-xl cursor-pointer transition-all duration-200 py-8 px-4"
      style={{
        border: `2px dashed ${isDragActive ? "var(--accent)" : "var(--border-strong)"}`,
        background: isDragActive ? "var(--accent-light)" : "var(--bg-card)",
      }}
    >
      <input {...getInputProps()} />
      <div
        className="w-12 h-12 rounded-full flex items-center justify-center mb-3"
        style={{ background: "var(--border)" }}
      >
        {isDragActive ? (
          <Camera className="w-5 h-5" style={{ color: "var(--accent)" }} />
        ) : (
          <Upload className="w-5 h-5" style={{ color: "var(--text-secondary)" }} />
        )}
      </div>
      <p className="text-[13px] font-medium">
        {isDragActive ? "이미지를 놓으세요" : "이미지 업로드"}
      </p>
      <p className="text-[11px] mt-1" style={{ color: "var(--text-muted)" }}>
        클릭하거나 드래그 · PNG, JPG, WEBP
      </p>
    </div>
  );
}
