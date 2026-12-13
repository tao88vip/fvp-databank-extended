use anyhow::{bail, Context, Result};
use image::{Rgba, RgbaImage};
use std::path::PathBuf;

const TILE_W: u32 = 30;
const TILE_H: u32 = 25;
const NEW_ROW_Y: u32 = 712;
const EXPANDED_HEIGHT: u32 = 837;
const MAX_BANK: u32 = 108;
const RIGHTMOST_TILE_INDEX: u32 = MAX_BANK - 46;
const EXPANDED_WIDTH: u32 = (RIGHTMOST_TILE_INDEX + 2) * TILE_W;
const TEMPLATE_X: u32 = 180;
const BACKGROUND: Rgba<u8> = Rgba([68, 40, 27, 153]);
const HIGHLIGHT: Rgba<u8> = Rgba([255, 255, 255, 245]);
const BANKS: [u32; 54] = [
    46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62,
    63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 84, 85, 86, 87,
    88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103,
    104, 105, 106, 107, 108,
];

#[derive(Clone)]
struct Glyph {
    width: u32,
    height: u32,
    pixels: Vec<Rgba<u8>>,
}

fn glyph_coverage(pixel: Rgba<u8>) -> f32 {
    let red = (pixel[0] as f32 - 73.0) / (255.0 - 73.0);
    let green = (pixel[1] as f32 - 43.0) / (255.0 - 43.0);
    let blue = (pixel[2] as f32 - 28.0) / (255.0 - 28.0);
    red.max(green).max(blue).clamp(0.0, 1.0)
}

fn extract_glyph(
    image: &RgbaImage,
    tile_x: u32,
    tile_y: u32,
    crop_x: Option<(u32, u32)>,
) -> Result<Glyph> {
    let (min_x, max_x) = crop_x.unwrap_or((2, 27));
    let mut bounds = None;

    for y in 5..21 {
        for x in min_x..max_x {
            let pixel = image.get_pixel(tile_x + x, tile_y + y);
            if glyph_coverage(*pixel) >= 0.03 {
                let (left, top, right, bottom) =
                    bounds.unwrap_or((x, y, x, y));
                bounds = Some((left.min(x), top.min(y), right.max(x), bottom.max(y)));
            }
        }
    }

    let (left, top, right, bottom) =
        bounds.context("No foreground glyph pixels found in source tile")?;
    let width = right - left + 1;
    let height = bottom - top + 1;
    let mut pixels = Vec::with_capacity((width * height) as usize);

    for y in top..=bottom {
        for x in left..=right {
            let pixel = *image.get_pixel(tile_x + x, tile_y + y);
            let coverage = glyph_coverage(pixel);
            pixels.push(if coverage >= 0.03 {
                Rgba([255, 255, 255, (coverage * 255.0).round() as u8])
            } else {
                Rgba([0, 0, 0, 0])
            });
        }
    }

    Ok(Glyph {
        width,
        height,
        pixels,
    })
}

fn erase_tile_interior(image: &mut RgbaImage, x: u32, y: u32, fill: Rgba<u8>) {
    for py in 2..23 {
        for px in 2..28 {
            image.put_pixel(x + px, y + py, fill);
        }
    }
}

fn blit_glyph(image: &mut RgbaImage, glyph: &Glyph, x: u32, y: u32) {
    for gy in 0..glyph.height {
        for gx in 0..glyph.width {
            let pixel = glyph.pixels[(gy * glyph.width + gx) as usize];
            if pixel[3] != 0 {
                image.put_pixel(x + gx, y + gy, pixel);
            }
        }
    }
}

fn extract_digit_glyphs(image: &RgbaImage, tile_y: u32) -> Result<Vec<Glyph>> {
    let mut glyphs = Vec::with_capacity(10);
    glyphs.push(extract_glyph(image, 270, tile_y, Some((14, 23)))?);
    for digit in 1..=9 {
        glyphs.push(extract_glyph(image, (digit - 1) * TILE_W, tile_y, None)?);
    }
    Ok(glyphs)
}

fn extract_ones_glyphs(image: &RgbaImage, tile_y: u32, highlighted: bool) -> Result<Vec<Glyph>> {
    let mut glyphs = Vec::with_capacity(10);
    for digit in 0..=9 {
        let pair_number = 10 + digit;
        let tile_x = (pair_number - 1) * TILE_W;
        glyphs.push(if highlighted {
            extract_highlight_glyph(image, tile_x, tile_y, Some((14, 27)))?
        } else {
            extract_glyph(image, tile_x, tile_y, Some((14, 27)))?
        });
    }
    Ok(glyphs)
}

fn extract_highlight_glyph(
    image: &RgbaImage,
    tile_x: u32,
    tile_y: u32,
    crop_x: Option<(u32, u32)>,
) -> Result<Glyph> {
    let (min_x, max_x) = crop_x.unwrap_or((2, 27));
    let mut bounds = None;

    for y in 5..21 {
        for x in min_x..max_x {
            let pixel = image.get_pixel(tile_x + x, tile_y + y);
            let delta = (255 - pixel[0])
                .max(255 - pixel[1])
                .max(255 - pixel[2]);
            if delta > 5 {
                let (left, top, right, bottom) = bounds.unwrap_or((x, y, x, y));
                bounds = Some((left.min(x), top.min(y), right.max(x), bottom.max(y)));
            }
        }
    }

    let (left, top, right, bottom) =
        bounds.context("No highlighted glyph pixels found in source tile")?;
    let width = right - left + 1;
    let height = bottom - top + 1;
    let mut pixels = Vec::with_capacity((width * height) as usize);

    for y in top..=bottom {
        for x in left..=right {
            let pixel = *image.get_pixel(tile_x + x, tile_y + y);
            let delta = (255 - pixel[0])
                .max(255 - pixel[1])
                .max(255 - pixel[2]);
            pixels.push(if delta > 5 {
                Rgba([pixel[0], pixel[1], pixel[2], 255])
            } else {
                Rgba([0, 0, 0, 0])
            });
        }
    }

    Ok(Glyph {
        width,
        height,
        pixels,
    })
}

fn extract_highlight_digit_glyphs(image: &RgbaImage, tile_y: u32) -> Result<Vec<Glyph>> {
    let mut glyphs = Vec::with_capacity(10);
    glyphs.push(extract_highlight_glyph(image, 270, tile_y, Some((14, 23)))?);
    for digit in 1..=9 {
        glyphs.push(extract_highlight_glyph(
            image,
            (digit - 1) * TILE_W,
            tile_y,
            None,
        )?);
    }
    Ok(glyphs)
}

fn main() -> Result<()> {
    let mut args = std::env::args_os().skip(1);
    let input = PathBuf::from(args.next().context("missing input PNG")?);
    let output = PathBuf::from(args.next().context("missing output PNG")?);
    if args.next().is_some() {
        bail!("usage: atlas_builder <input.png> <output.png>");
    }

    let source = image::open(&input)
        .with_context(|| format!("open {}", input.display()))?
        .to_rgba8();
    let (width, height) = source.dimensions();
    if width != 900 || height != 712 {
        bail!("unexpected atlas dimensions: {width}x{height}");
    }

    let mut result = RgbaImage::new(EXPANDED_WIDTH, EXPANDED_HEIGHT);
    for y in 0..height {
        for x in 0..width {
            result.put_pixel(x, y, *source.get_pixel(x, y));
        }
    }
    let normal_tens_glyphs = extract_digit_glyphs(&source, 432)?;
    let normal_ones_glyphs = extract_ones_glyphs(&source, 432, false)?;
    let highlighted_tens_glyphs = extract_highlight_digit_glyphs(&source, 482)?;
    let highlighted_ones_glyphs = extract_ones_glyphs(&source, 482, true)?;
    let states = [
        (457, &normal_tens_glyphs, &normal_ones_glyphs, BACKGROUND),
        (482, &highlighted_tens_glyphs, &highlighted_ones_glyphs, HIGHLIGHT),
        (507, &highlighted_tens_glyphs, &highlighted_ones_glyphs, HIGHLIGHT),
    ];

    for (state_index, (template_y, tens_glyphs, ones_glyphs, fill)) in states.into_iter().enumerate() {
        for bank in BANKS {
            let index = bank - 46;
            let tile_x = index as u32 * TILE_W;
            let tile_y = NEW_ROW_Y + state_index as u32 * (TILE_H * 2);

            for py in 0..TILE_H {
                for px in 0..TILE_W {
                    let pixel = *source.get_pixel(TEMPLATE_X + px, template_y + py);
                    result.put_pixel(tile_x + px, tile_y + py, pixel);
                }
            }
            erase_tile_interior(&mut result, tile_x, tile_y, fill);

            let hundreds = bank / 100;
            let tens = (bank % 100) / 10;
            let ones = bank % 10;
            if hundreds > 1 || !(0..=9).contains(&tens) {
                bail!("unsupported tens digit for bank {bank}");
            }

            let tens_glyph = &tens_glyphs[tens as usize];
            let ones_glyph = &ones_glyphs[ones as usize];
            if hundreds == 1 {
                let hundreds_glyph = &tens_glyphs[1];
                let pair_width =
                    hundreds_glyph.width + 1 + tens_glyph.width + 1 + ones_glyph.width;
                let pair_x = (TILE_W - pair_width) / 2;
                blit_glyph(&mut result, hundreds_glyph, tile_x + pair_x, tile_y + 7);
                blit_glyph(
                    &mut result,
                    tens_glyph,
                    tile_x + pair_x + hundreds_glyph.width + 1,
                    tile_y + 7,
                );
                blit_glyph(
                    &mut result,
                    ones_glyph,
                    tile_x + pair_x + hundreds_glyph.width + 1 + tens_glyph.width + 1,
                    tile_y + 7,
                );
            } else if tens == 0 {
                let ones_x = tile_x + (TILE_W - ones_glyph.width) / 2;
                blit_glyph(&mut result, ones_glyph, ones_x, tile_y + 7);
            } else {
                let pair_width = tens_glyph.width + 1 + ones_glyph.width;
                let pair_x = (TILE_W - pair_width) / 2;
                blit_glyph(&mut result, tens_glyph, tile_x + pair_x, tile_y + 7);
                blit_glyph(
                    &mut result,
                    ones_glyph,
                    tile_x + pair_x + tens_glyph.width + 1,
                    tile_y + 7,
                );
            }
        }

        // Mirror the rightmost bank into the otherwise-unowned trailing tile.
        let state_y = NEW_ROW_Y + state_index as u32 * (TILE_H * 2);
        for py in 0..TILE_H {
            for px in 0..TILE_W {
                let pixel = *result.get_pixel(
                    RIGHTMOST_TILE_INDEX * TILE_W + px,
                    state_y + py,
                );
                result.put_pixel(
                    (RIGHTMOST_TILE_INDEX + 1) * TILE_W + px,
                    state_y + py,
                    pixel,
                );
            }
        }
    }

    result
        .save_with_format(&output, image::ImageFormat::Png)
        .with_context(|| format!("write {}", output.display()))?;
    println!("output={}", output.display());
    println!("new rows y={NEW_ROW_Y}, {}, {}", NEW_ROW_Y + TILE_H * 2, NEW_ROW_Y + TILE_H * 4);
    println!("banks=46..74,84..108; size={EXPANDED_WIDTH}x{EXPANDED_HEIGHT}");
    Ok(())
}
