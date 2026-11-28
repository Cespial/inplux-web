// Máscara de persona (Vision, calidad alta) para cada JPG de una carpeta → <salida>/<nombre>.png en escala de grises.
// uso: ./mascaras entrada/ salida/
import Foundation
import Vision
import CoreImage

let a = CommandLine.arguments
let fm = FileManager.default
let ent = URL(fileURLWithPath: a[1]), sal = URL(fileURLWithPath: a[2])
try? fm.createDirectory(at: sal, withIntermediateDirectories: true)
let ctx = CIContext()
let gris = CGColorSpace(name: CGColorSpace.linearGray)!
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
for f in (try fm.contentsOfDirectory(atPath: ent.path)).sorted() where f.hasSuffix(".jpg") {
    let u = ent.appendingPathComponent(f)
    guard let ci = CIImage(contentsOf: u) else { continue }
    let h = VNImageRequestHandler(ciImage: ci)
    try h.perform([req])
    guard let buf = req.results?.first?.pixelBuffer else { continue }
    var m = CIImage(cvPixelBuffer: buf)
    m = m.transformed(by: CGAffineTransform(scaleX: ci.extent.width / m.extent.width, y: ci.extent.height / m.extent.height))
    let dst = sal.appendingPathComponent((f as NSString).deletingPathExtension + ".png")
    try ctx.writePNGRepresentation(of: m, to: dst, format: .L8, colorSpace: gris)
}
print("ok")
