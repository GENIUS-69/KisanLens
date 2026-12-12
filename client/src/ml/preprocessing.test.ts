import { describe, expect, it } from 'vitest';
import {
  CROP_SIZE,
  getCropOffset,
  getResizeDimensions,
  rgbaToTensor,
} from './preprocessing';

describe('image preprocessing', () => {
  it('resizes portrait images while preserving aspect ratio', () => {
    expect(getResizeDimensions(400, 800)).toEqual({
      width: 256,
      height: 512,
    });
  });

  it('resizes landscape images while preserving aspect ratio', () => {
    expect(getResizeDimensions(800, 400)).toEqual({
      width: 512,
      height: 256,
    });
  });

  it('handles square images', () => {
    expect(getResizeDimensions(500, 500)).toEqual({
      width: 256,
      height: 256,
    });
  });

  it('rejects invalid image dimensions', () => {
    expect(() => getResizeDimensions(0, 100)).toThrow(
      'Image dimensions must be positive integers.',
    );
    expect(() => getResizeDimensions(100, -1)).toThrow(
      'Image dimensions must be positive integers.',
    );
  });

  it('converts RGBA pixels into normalized RGB NCHW data', () => {
    const pixels = new Uint8ClampedArray(CROP_SIZE * CROP_SIZE * 4);

    for (let index = 0; index < CROP_SIZE * CROP_SIZE; index += 1) {
      pixels[index * 4] = 255;
      pixels[index * 4 + 1] = 128;
      pixels[index * 4 + 2] = 0;
      pixels[index * 4 + 3] = 255;
    }

    const tensor = rgbaToTensor(pixels);
    const planeSize = CROP_SIZE * CROP_SIZE;

    expect(tensor).toHaveLength(3 * planeSize);
    expect(tensor[0]).toBeCloseTo((1 - 0.485) / 0.229, 5);
    expect(tensor[planeSize]).toBeCloseTo((128 / 255 - 0.456) / 0.224, 5);
    expect(tensor[planeSize * 2]).toBeCloseTo((0 - 0.406) / 0.225, 5);
  });

  it('rejects RGBA data with an incorrect size', () => {
    expect(() => rgbaToTensor(new Uint8ClampedArray(16))).toThrow(
      'Invalid RGBA image data',
    );
  });
});

describe('Python-compatible crop rounding', () => {
  it('returns zero when the resized dimension equals the crop size', () => {
    expect(getCropOffset(224)).toBe(0);
  });

  it('handles an even crop margin', () => {
    expect(getCropOffset(378)).toBe(77);
  });

  it('rejects dimensions smaller than the crop size or non-integers', () => {
    expect(() => getCropOffset(223)).toThrow(
      'Image dimension must be an integer at least as large as the crop size.',
    );
    expect(() => getCropOffset(224.5)).toThrow(
      'Image dimension must be an integer at least as large as the crop size.',
    );
  });

  it('rounds odd crop margins to the nearest even integer', () => {
    // (379 - 224) / 2 = 77.5 -> 78
    expect(getCropOffset(379)).toBe(78);
  });

  it('rounds exact half values to the even integer', () => {
    // 76.5 -> 76, 77.5 -> 78
    expect(getCropOffset(377)).toBe(76);
    expect(getCropOffset(379)).toBe(78);
  });
});
