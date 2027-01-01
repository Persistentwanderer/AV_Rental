// Auto-crop excess uniform white/transparent margins on studio product photos.
//
// Safety rules:
// - Never crops photos unless >=90% of the 2px outer perimeter is near-white (RGB>=242) or transparent (A<=15).
// - Adds 5% uniform padding (clamped 8..36 px) so subjects breathe naturally without clipping.
// - Skips files if cropping saves less than 8% on both axes or yields tiny (<100x60) dimensions.
// - For .webp files, uses macOS /usr/bin/sips; if output bytes are PNG rather than RIFF/WEBP,
//   renames to .png and updates product_photos_manifest.json so magic bytes always match extensions.
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"image"
	"image/draw"
	"image/jpeg"
	"image/png"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

const (
	imagesDir    = "apps/av_rental/av_rental/public/images/products"
	manifestPath = "apps/av_rental/av_rental/product_photos_manifest.json"
	urlPrefix    = "/assets/av_rental/images/products/"
)

func isBg(r, g, b, a uint8) bool {
	if a <= 15 {
		return true
	}
	return r >= 242 && g >= 242 && b >= 242
}

func isSolidContent(r, g, b, a uint8) bool {
	if a <= 20 {
		return false
	}
	return !(r >= 238 && g >= 238 && b >= 238)
}

func toNRGBA(img image.Image) *image.NRGBA {
	if n, ok := img.(*image.NRGBA); ok {
		return n
	}
	b := img.Bounds()
	dst := image.NewNRGBA(image.Rect(0, 0, b.Dx(), b.Dy()))
	draw.Draw(dst, dst.Bounds(), img, b.Min, draw.Src)
	return dst
}

func findCropRect(img *image.NRGBA) (rect image.Rectangle, ok bool) {
	w, h := img.Bounds().Dx(), img.Bounds().Dy()
	if w < 120 || h < 80 {
		return image.Rectangle{}, false
	}
	pix := img.Pix
	stride := img.Stride

	bgCount, totalBorder := 0, 0
	for y := 0; y < h; y++ {
		for x := 0; x < w; x++ {
			if x < 2 || x >= w-2 || y < 2 || y >= h-2 {
				off := y*stride + x*4
				totalBorder++
				if isBg(pix[off], pix[off+1], pix[off+2], pix[off+3]) {
					bgCount++
				}
			}
		}
	}
	if totalBorder == 0 || float64(bgCount)/float64(totalBorder) < 0.90 {
		return image.Rectangle{}, false
	}

	minX, minY, maxX, maxY := w, h, -1, -1
	for y := 0; y < h; y++ {
		for x := 0; x < w; x++ {
			off := y*stride + x*4
			if isSolidContent(pix[off], pix[off+1], pix[off+2], pix[off+3]) {
				if x < minX {
					minX = x
				}
				if x > maxX {
					maxX = x
				}
				if y < minY {
					minY = y
				}
				if y > maxY {
					maxY = y
				}
			}
		}
	}
	if maxX < minX || maxY < minY {
		return image.Rectangle{}, false
	}

	objW := maxX - minX + 1
	objH := maxY - minY + 1
	maxDim := objW
	if objH > maxDim {
		maxDim = objH
	}
	pad := int(float64(maxDim) * 0.05)
	if pad < 8 {
		pad = 8
	}
	if pad > 36 {
		pad = 36
	}
	x0 := max(0, minX-pad)
	y0 := max(0, minY-pad)
	x1 := min(w, maxX+1+pad)
	y1 := min(h, maxY+1+pad)
	cw, ch := x1-x0, y1-y0
	if cw < 100 || ch < 60 {
		return image.Rectangle{}, false
	}
	if float64(cw) > float64(w)*0.92 && float64(ch) > float64(h)*0.92 {
		return image.Rectangle{}, false
	}
	return image.Rect(x0, y0, x1, y1), true
}

func isWebP(b []byte) bool {
	return len(b) >= 12 && string(b[0:4]) == "RIFF" && string(b[8:12]) == "WEBP"
}

func main() {
	manifestRaw, err := os.ReadFile(manifestPath)
	if err != nil {
		panic(err)
	}
	manifest := map[string]map[string]any{}
	if err := json.Unmarshal(manifestRaw, &manifest); err != nil {
		panic(err)
	}

	entries, err := os.ReadDir(imagesDir)
	if err != nil {
		panic(err)
	}

	cropped, skipped, renamed := 0, 0, 0
	for _, e := range entries {
		if e.IsDir() {
			continue
		}
		name := e.Name()
		ext := strings.ToLower(filepath.Ext(name))
		if ext != ".jpg" && ext != ".jpeg" && ext != ".png" && ext != ".webp" {
			continue
		}
		full := filepath.Join(imagesDir, name)
		sku := strings.TrimSuffix(name, filepath.Ext(name))

		var decoded image.Image
		var tmpDecode string
		if ext == ".webp" {
			tmpDecode = filepath.Join(os.TempDir(), sku+"-decode.png")
			cmd := exec.Command("/usr/bin/sips", "-s", "format", "png", full, "--out", tmpDecode)
			if out, err := cmd.CombinedOutput(); err != nil {
				fmt.Printf("[SKIP] %s sips decode error: %v %s\n", name, err, string(out))
				skipped++
				continue
			}
			defer os.Remove(tmpDecode)
			f, err := os.Open(tmpDecode)
			if err != nil {
				skipped++
				continue
			}
			decoded, err = png.Decode(f)
			f.Close()
			if err != nil {
				skipped++
				continue
			}
		} else {
			f, err := os.Open(full)
			if err != nil {
				skipped++
				continue
			}
			if ext == ".png" {
				decoded, err = png.Decode(f)
			} else {
				decoded, err = jpeg.Decode(f)
			}
			f.Close()
			if err != nil {
				skipped++
				continue
			}
		}

		nrgba := toNRGBA(decoded)
		rect, should := findCropRect(nrgba)
		if !should {
			skipped++
			continue
		}
		origW, origH := nrgba.Bounds().Dx(), nrgba.Bounds().Dy()
		sub := nrgba.SubImage(rect)

		if ext == ".png" {
			var buf bytes.Buffer
			if err := png.Encode(&buf, sub); err != nil {
				skipped++
				continue
			}
			if err := os.WriteFile(full, buf.Bytes(), 0o644); err != nil {
				panic(err)
			}
			if m, ok := manifest[sku]; ok {
				m["file_bytes"] = buf.Len()
			}
		} else if ext == ".jpg" || ext == ".jpeg" {
			var buf bytes.Buffer
			if err := jpeg.Encode(&buf, sub, &jpeg.Options{Quality: 92}); err != nil {
				skipped++
				continue
			}
			if err := os.WriteFile(full, buf.Bytes(), 0o644); err != nil {
				panic(err)
			}
			if m, ok := manifest[sku]; ok {
				m["file_bytes"] = buf.Len()
			}
		} else {
			// .webp: try cropping via sips; fall back to saving cropped .png and updating manifest.
			tmpOut := filepath.Join(os.TempDir(), sku+"-crop.webp")
			raw, err := os.ReadFile(full)
			if err != nil {
				skipped++
				continue
			}
			_ = os.WriteFile(tmpOut, raw, 0o644)
			cmd := exec.Command("/usr/bin/sips",
				"--cropOffset", fmt.Sprintf("%d", rect.Min.Y), fmt.Sprintf("%d", rect.Min.X),
				"--cropToHeightWidth", fmt.Sprintf("%d", rect.Dy()), fmt.Sprintf("%d", rect.Dx()),
				tmpOut,
			)
			_, cmdErr := cmd.CombinedOutput()
			outBytes, readErr := os.ReadFile(tmpOut)
			os.Remove(tmpOut)
			if cmdErr == nil && readErr == nil && isWebP(outBytes) {
				if err := os.WriteFile(full, outBytes, 0o644); err != nil {
					panic(err)
				}
				if m, ok := manifest[sku]; ok {
					m["file_bytes"] = len(outBytes)
				}
			} else {
				var buf bytes.Buffer
				if err := png.Encode(&buf, sub); err != nil {
					skipped++
					continue
				}
				newName := sku + ".png"
				newFull := filepath.Join(imagesDir, newName)
				if err := os.WriteFile(newFull, buf.Bytes(), 0o644); err != nil {
					panic(err)
				}
				_ = os.Remove(full)
				if m, ok := manifest[sku]; ok {
					m["image"] = urlPrefix + newName
					m["file_bytes"] = buf.Len()
				}
				renamed++
			}
		}
		cropped++
		fmt.Printf("[CROP] %s: %dx%d -> %dx%d\n", name, origW, origH, rect.Dx(), rect.Dy())
	}

	out, err := json.MarshalIndent(manifest, "", "  ")
	if err != nil {
		panic(err)
	}
	if err := os.WriteFile(manifestPath, append(out, '\n'), 0o644); err != nil {
		panic(err)
	}
	fmt.Printf("Done: cropped=%d renamed_webp_to_png=%d skipped=%d\n", cropped, renamed, skipped)
}
