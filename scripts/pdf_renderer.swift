import Foundation
import PDFKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

guard CommandLine.arguments.count >= 2 else {
    fputs("Usage: pdf_renderer <pdf_path>\n", stderr)
    exit(1)
}

let pdfPath = CommandLine.arguments[1]
let pdfURL = URL(fileURLWithPath: pdfPath)
guard let doc = PDFDocument(url: pdfURL) else {
    fputs("Failed to open PDF at \(pdfPath)\n", stderr)
    exit(1)
}

struct Span {
    let pageIndex: Int // 1-based
    let yBottom: CGFloat
    let yTop: CGFloat
}

func renderSpans(doc: PDFDocument, spans: [Span], scale: CGFloat, outPath: String) -> Bool {
    let xLeft: CGFloat = 64.0
    let xRight: CGFloat = 548.0
    let cropW: CGFloat = xRight - xLeft
    let padX: CGFloat = 14.0
    let padY: CGFloat = 12.0

    let validSpans = spans.filter { $0.yTop > $0.yBottom + 1.0 && $0.pageIndex >= 1 && $0.pageIndex <= doc.pageCount }
    guard !validSpans.isEmpty else { return false }

    let contentH = validSpans.reduce(CGFloat(0)) { $0 + ($1.yTop - $1.yBottom) }
    let totalW = cropW + padX * 2.0
    let totalH = contentH + padY * 2.0

    let pxW = max(1, Int(ceil(totalW * scale)))
    let pxH = max(1, Int(ceil(totalH * scale)))

    let colorSpace = CGColorSpaceCreateDeviceRGB()
    guard let ctx = CGContext(
        data: nil,
        width: pxW,
        height: pxH,
        bitsPerComponent: 8,
        bytesPerRow: 0,
        space: colorSpace,
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else {
        return false
    }

    ctx.interpolationQuality = .high
    ctx.setAllowsAntialiasing(true)
    ctx.setShouldAntialias(true)

    // Fill pure white background
    ctx.setFillColor(red: 1.0, green: 1.0, blue: 1.0, alpha: 1.0)
    ctx.fill(CGRect(x: 0, y: 0, width: CGFloat(pxW), height: CGFloat(pxH)))

    var cursorTop = totalH - padY
    for span in validSpans {
        guard let page = doc.page(at: span.pageIndex - 1) else { continue }
        let h = span.yTop - span.yBottom
        ctx.saveGState()
        ctx.scaleBy(x: scale, y: scale)
        let targetRect = CGRect(x: padX, y: cursorTop - h, width: cropW, height: h)
        ctx.clip(to: targetRect)
        ctx.translateBy(x: padX - xLeft, y: (cursorTop - h) - span.yBottom)
        page.draw(with: .mediaBox, to: ctx)
        ctx.restoreGState()
        cursorTop -= h
    }

    guard let cgImage = ctx.makeImage() else { return false }
    let outURL = URL(fileURLWithPath: outPath)
    guard let dest = CGImageDestinationCreateWithURL(outURL as CFURL, UTType.png.identifier as CFString, 1, nil) else {
        return false
    }
    CGImageDestinationAddImage(dest, cgImage, nil)
    return CGImageDestinationFinalize(dest)
}

// Protocol over stdin:
// RENDER|<out_path>|<scale>|<page>:<yBottom>:<yTop>,<page>:<yBottom>:<yTop>
// PING
setbuf(stdout, nil)
print("READY \(doc.pageCount)")

while let line = readLine() {
    let trimmed = line.trimmingCharacters(in: .whitespacesAndNewlines)
    if trimmed.isEmpty { continue }
    if trimmed == "PING" {
        print("PONG")
        continue
    }
    if trimmed == "QUIT" {
        break
    }
    let parts = trimmed.split(separator: "|", omittingEmptySubsequences: false).map(String.init)
    guard parts.count == 4, parts[0] == "RENDER" else {
        print("ERR Invalid command")
        continue
    }
    let outPath = parts[1]
    let scale = CGFloat(Double(parts[2]) ?? 2.25)
    let spanTokens = parts[3].split(separator: ",")
    var spans: [Span] = []
    for tok in spanTokens {
        let fields = tok.split(separator: ":").map(String.init)
        if fields.count == 3,
           let p = Int(fields[0]),
           let yb = Double(fields[1]),
           let yt = Double(fields[2]) {
            spans.append(Span(pageIndex: p, yBottom: CGFloat(yb), yTop: CGFloat(yt)))
        }
    }
    if renderSpans(doc: doc, spans: spans, scale: scale, outPath: outPath) {
        print("OK \(outPath)")
    } else {
        print("ERR Failed to render")
    }
}
