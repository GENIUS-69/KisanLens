export const RESIZE_SIZE = 256;
export const CROP_SIZE = 224;

const CHANNELS = 3;
const BYTES_PER_PIXEL = 4;

const MEAN = [0.485, 0.456, 0.406] as const;
const STD = [0.229, 0.224, 0.225] as const;

export interface ImageDimensions {
  width: number;
  height: number;
}

export function getResizeDimensions(
  width: number,
  height: number,
): ImageDimensions {
  if (
    !Number.isInteger(width) ||
    !Number.isInteger(height) ||
    width <= 0 ||
    height <= 0
  ) {
    throw new Error('Image dimensions must be positive integers.');
  }

  if (width <= height) {
    return {
      width: RESIZE_SIZE,
      height: Math.floor((height * RESIZE_SIZE) / width),
    };
  }

  return {
    width: Math.floor((width * RESIZE_SIZE) / height),
    height: RESIZE_SIZE,
  };
}

export function rgbaToTensor(pixels: Uint8ClampedArray): Float32Array {
  const expectedPixels = CROP_SIZE * CROP_SIZE;

  if (pixels.length !== expectedPixels * BYTES_PER_PIXEL) {
    throw new Error(
      `Invalid RGBA image data: expected ${expectedPixels * BYTES_PER_PIXEL} values, received ${pixels.length}.`,
    );
  }

  const tensor = new Float32Array(CHANNELS * expectedPixels);

  for (let pixel = 0; pixel < expectedPixels; pixel += 1) {
    const sourceOffset = pixel * BYTES_PER_PIXEL;

    for (let channel = 0; channel < CHANNELS; channel += 1) {
      const value = pixels[sourceOffset + channel]! / 255;
      const normalized = (value - MEAN[channel]!) / STD[channel]!;

      tensor[channel * expectedPixels + pixel] = normalized;
    }
  }

  return tensor;
}

function roundToEven(value: number): number {
  const lower = Math.floor(value);
  const fraction = value - lower;

  if (fraction < 0.5) return lower;
  if (fraction > 0.5) return lower + 1;

  return lower % 2 === 0 ? lower : lower + 1;
}

export function getCropOffset(dimension: number): number {
  if (!Number.isInteger(dimension) || dimension < CROP_SIZE) {
    throw new Error(
      'Image dimension must be an integer at least as large as the crop size.',
    );
  }

  return roundToEven((dimension - CROP_SIZE) / 2);
}

export async function preprocessImage(file: Blob): Promise<Float32Array> {
  if (typeof createImageBitmap !== 'function') {
    throw new Error('This browser does not support image decoding.');
  }

  const bitmap = await createImageBitmap(file);

  try {
    const resized = getResizeDimensions(bitmap.width, bitmap.height);

    const canvas = document.createElement('canvas');
    canvas.width = resized.width;
    canvas.height = resized.height;

    const context = canvas.getContext('2d');

    if (!context) {
      throw new Error('Unable to create an image processing canvas.');
    }

    context.imageSmoothingEnabled = true;
    context.imageSmoothingQuality = 'high';
    context.drawImage(bitmap, 0, 0, resized.width, resized.height);

    const cropLeft = getCropOffset(resized.width);
    const cropTop = getCropOffset(resized.height);

    const cropped = context.getImageData(
      cropLeft,
      cropTop,
      CROP_SIZE,
      CROP_SIZE,
    );

    return rgbaToTensor(cropped.data);
  } finally {
    bitmap.close();
  }
}
