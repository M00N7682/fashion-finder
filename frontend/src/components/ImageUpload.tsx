"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { Upload, X, Image as ImageIcon } from "lucide-react";
import { cn } from "@/lib/utils";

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

  return (
    <div
      {...getRootProps()}
      className={cn(
        "relative flex flex-col items-center justify-center rounded-xl border-2 border-dashed transition-all duration-200 cursor-pointer",
        "hover:border-foreground/30 hover:bg-accent/50",
        isDragActive
          ? "border-foreground/50 bg-accent/80 scale-[1.02]"
          : "border-border bg-card",
        preview ? "p-2" : "p-8"
      )}
    >
      <input {...getInputProps()} />

      {preview ? (
        <div className="relative w-full aspect-square max-w-[280px]">
          <img
            src={preview}
            alt="업로드된 이미지"
            className="w-full h-full object-contain rounded-lg"
          />
          <button
            onClick={handleRemove}
            className="absolute -top-2 -right-2 p-1.5 rounded-full bg-foreground text-background shadow-lg hover:scale-110 transition-transform"
          >
            <X className="w-3.5 h-3.5" />
          </button>
          <div className="absolute bottom-2 left-2 right-2 bg-black/60 text-white text-xs py-1.5 px-3 rounded-md backdrop-blur-sm truncate">
            {selectedImage?.name}
          </div>
        </div>
      ) : (
        <div className="flex flex-col items-center gap-3 text-muted-foreground">
          <div className="p-4 rounded-full bg-accent">
            {isDragActive ? (
              <ImageIcon className="w-8 h-8 text-foreground" />
            ) : (
              <Upload className="w-8 h-8" />
            )}
          </div>
          <div className="text-center">
            <p className="text-sm font-medium text-foreground">
              {isDragActive ? "이미지를 놓으세요" : "이미지를 드래그하거나 클릭"}
            </p>
            <p className="text-xs mt-1 text-muted-foreground">
              PNG, JPG, WEBP (최대 10MB)
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
