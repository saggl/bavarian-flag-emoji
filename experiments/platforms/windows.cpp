#include <windows.h>
#include <d2d1_1.h>
#include <dwrite.h>
#include <wincodec.h>
#include <wrl/client.h>
#include <fstream>
#include <string>
#include <cstdio>

#pragma comment(lib, "d2d1.lib")
#pragma comment(lib, "dwrite.lib")
#pragma comment(lib, "ole32.lib")
#pragma comment(lib, "windowscodecs.lib")
using Microsoft::WRL::ComPtr;

void check(HRESULT result) {
    if (FAILED(result)) {
        std::fprintf(stderr, "HRESULT 0x%08lx\n", result);
        std::exit(1);
    }
}

int main() {
    check(CoInitializeEx(nullptr, COINIT_MULTITHREADED));
    ComPtr<IWICImagingFactory> images;
    check(CoCreateInstance(CLSID_WICImagingFactory, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&images)));
    ComPtr<IWICBitmap> bitmap;
    check(images->CreateBitmap(1280, 160, GUID_WICPixelFormat32bppPBGRA, WICBitmapCacheOnLoad, &bitmap));
    ComPtr<ID2D1Factory> drawing;
    check(D2D1CreateFactory(D2D1_FACTORY_TYPE_SINGLE_THREADED, drawing.GetAddressOf()));
    ComPtr<ID2D1RenderTarget> target;
    check(drawing->CreateWicBitmapRenderTarget(bitmap.Get(), D2D1::RenderTargetProperties(), &target));
    target->SetDpi(96, 96);
    ComPtr<ID2D1SolidColorBrush> brush;
    check(target->CreateSolidColorBrush(D2D1::ColorF(D2D1::ColorF::Black), &brush));
    ComPtr<IDWriteFactory> write;
    check(DWriteCreateFactory(DWRITE_FACTORY_TYPE_SHARED, __uuidof(IDWriteFactory),
                              reinterpret_cast<IUnknown**>(write.GetAddressOf())));
    ComPtr<IDWriteTextFormat> format;
    check(write->CreateTextFormat(L"Segoe UI", nullptr, DWRITE_FONT_WEIGHT_NORMAL,
          DWRITE_FONT_STYLE_NORMAL, DWRITE_FONT_STRETCH_NORMAL, 80, L"en-us", &format));
    check(format->SetTextAlignment(DWRITE_TEXT_ALIGNMENT_CENTER));
    check(format->SetParagraphAlignment(DWRITE_PARAGRAPH_ALIGNMENT_CENTER));
    check(format->SetWordWrapping(DWRITE_WORD_WRAPPING_NO_WRAP));
    target->BeginDraw();
    target->Clear(D2D1::ColorF(D2D1::ColorF::White));
    std::ifstream input("results/samples.txt");
    std::string utf8;
    int i = 0;
    while (std::getline(input, utf8)) {
        wchar_t text[64];
        int n = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, utf8.data(), int(utf8.size()), text, 64);
        if (!n) return 1;
        auto rect = D2D1::RectF(160.f * i, 0, 160.f * (i + 1), 160);
        target->DrawText(text, n, format.Get(), rect, brush.Get(), D2D1_DRAW_TEXT_OPTIONS_ENABLE_COLOR_FONT);
        ++i;
    }
    check(target->EndDraw());
    if (i != 8) return 1;
    ComPtr<IWICStream> output;
    check(images->CreateStream(&output));
    check(output->InitializeFromFilename(L"results/windows.png", GENERIC_WRITE));
    ComPtr<IWICBitmapEncoder> png;
    check(images->CreateEncoder(GUID_ContainerFormatPng, nullptr, &png));
    check(png->Initialize(output.Get(), WICBitmapEncoderNoCache));
    ComPtr<IWICBitmapFrameEncode> frame;
    check(png->CreateNewFrame(&frame, nullptr));
    check(frame->Initialize(nullptr));
    check(frame->WriteSource(bitmap.Get(), nullptr));
    check(frame->Commit());
    check(png->Commit());
}
