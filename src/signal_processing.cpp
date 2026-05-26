#include "brainstim/signal_processing.h"

#include <cmath>
#include <stdexcept>

namespace brainstim {

namespace {

constexpr double Pi = 3.14159265358979323846;

}  // namespace

double bandPowerDft(const std::vector<double>& samples, const BandPowerConfig& config)
{
    if (samples.empty()) {
        throw std::invalid_argument("samples must not be empty");
    }
    if (config.sampleRateHz <= 0.0 || config.lowHz < 0.0 || config.highHz < config.lowHz) {
        throw std::invalid_argument("invalid band power config");
    }

    const auto n = static_cast<int>(samples.size());
    const double sampleCount = static_cast<double>(n);
    const double binHz = config.sampleRateHz / sampleCount;
    double power = 0.0;

    for (int bin = 0; bin <= n / 2; ++bin) {
        const double frequencyHz = bin * binHz;
        if (frequencyHz < config.lowHz || frequencyHz > config.highHz) continue;

        double re = 0.0;
        double im = 0.0;
        for (int i = 0; i < n; ++i) {
            const double angle = -2.0 * Pi * static_cast<double>(bin) * static_cast<double>(i) / sampleCount;
            re += samples[i] * std::cos(angle);
            im += samples[i] * std::sin(angle);
        }

        power += (re * re + im * im) / (sampleCount * sampleCount);
    }

    return power;
}

}  // namespace brainstim
