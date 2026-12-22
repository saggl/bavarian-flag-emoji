import Foundation
import CoreText
import ImageIO

let samples = CommandLine.arguments[1].components(separatedBy: "\n")
let context = CGContext(data: nil, width: 160 * samples.count, height: 160,
                        bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
context.setFillColor(gray: 1, alpha: 1)
context.fill(CGRect(x: 0, y: 0, width: context.width, height: context.height))
context.setFillColor(gray: 0, alpha: 1)
let font = CTFontCreateUIFontForLanguage(.system, 80, nil)!
print(ProcessInfo.processInfo.operatingSystemVersionString)
for (i, sample) in samples.enumerated() {
    let text = NSAttributedString(string: sample, attributes: [
        NSAttributedString.Key(kCTFontAttributeName as String): font
    ])
    let line = CTLineCreateWithAttributedString(text)
    let width = CTLineGetTypographicBounds(line, nil, nil, nil)
    context.textPosition = CGPoint(x: Double(i * 160 + 80) - width / 2, y: 50)
    CTLineDraw(line, context)
    for run in CTLineGetGlyphRuns(line) as! [CTRun] {
        let attributes = CTRunGetAttributes(run) as NSDictionary
        let actual = attributes[kCTFontAttributeName] as! CTFont
        print(i, CTFontCopyPostScriptName(actual), CTFontCopyName(actual, kCTFontVersionNameKey) ?? "?" as CFString,
              CTRunGetGlyphCount(run), "glyphs")
    }
}
let data = NSMutableData()
let png = CGImageDestinationCreateWithData(data, "public.png" as CFString, 1, nil)!
CGImageDestinationAddImage(png, context.makeImage()!, nil)
precondition(CGImageDestinationFinalize(png))
print(data.base64EncodedString())
