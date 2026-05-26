#include "brainstim/stream_processor.h"

#include "brainstim/signal_processing.h"

#include <algorithm>
#include <cmath>
#include <numeric>
#include <stdexcept>
#include <utility>

namespace brainstim {

namespace {

constexpr double Pi = 3.14159265358979323846;

void validateRawChannels(const std::vector<std::vector<double>>& rawChannels)
{
    if (rawChannels.size() != ElectrodeGrid::Count) {
        throw std::invalid_argument("rawChannels must contain exactly 32 channels");
    }
    if (rawChannels.empty() || rawChannels[0].empty()) {
        throw std::invalid_argument("rawChannels must not be empty");
    }
    const auto sampleCount = rawChannels[0].size();
    for (const auto& channel : rawChannels) {
        if (channel.size() != sampleCount) {
            throw std::invalid_argument("all raw channels must have the same sample count");
        }
    }
}

void validateConfig(const StreamProcessorConfig& config)
{
    if (config.inputSampleRateHz <= 0.0 || config.targetSampleRateHz <= 0.0) {
        throw std::invalid_argument("sample rates must be positive");
    }
    if (config.highPassHz < 0.0 || config.lowPassHz <= 0.0 || config.highPassHz >= config.lowPassHz) {
        throw std::invalid_argument("invalid band-pass frequencies");
    }
    if (config.psdLowHz < 0.0 || config.psdHighHz < config.psdLowHz) {
        throw std::invalid_argument("invalid PSD band");
    }
    if (config.windowSeconds <= 0.0 || config.stepSeconds <= 0.0) {
        throw std::invalid_argument("window and step must be positive");
    }
    if (config.notchQ <= 0.0) {
        throw std::invalid_argument("notch Q must be positive");
    }
}

std::vector<double> downsampleByFactor(const std::vector<double>& input, int factor)
{
    std::vector<double> output;
    output.reserve((input.size() + static_cast<std::size_t>(factor) - 1) / static_cast<std::size_t>(factor));
    for (std::size_t i = 0; i < input.size(); i += static_cast<std::size_t>(factor)) {
        output.push_back(input[i]);
    }
    return output;
}

std::vector<double> highPassFirstOrder(const std::vector<double>& input, double sampleRateHz, double cutoffHz)
{
    if (input.empty() || cutoffHz <= 0.0) return input;

    const double dt = 1.0 / sampleRateHz;
    const double rc = 1.0 / (2.0 * Pi * cutoffHz);
    const double alpha = rc / (rc + dt);

    std::vector<double> output(input.size(), 0.0);
    double previousInput = input[0];
    double previousOutput = 0.0;
    for (std::size_t i = 1; i < input.size(); ++i) {
        const double value = alpha * (previousOutput + input[i] - previousInput);
        output[i] = value;
        previousInput = input[i];
        previousOutput = value;
    }
    return output;
}

std::vector<double> lowPassFirstOrder(const std::vector<double>& input, double sampleRateHz, double cutoffHz)
{
    if (input.empty()) return input;

    const double dt = 1.0 / sampleRateHz;
    const double rc = 1.0 / (2.0 * Pi * cutoffHz);
    const double alpha = dt / (rc + dt);

    std::vector<double> output(input.size(), input[0]);
    for (std::size_t i = 1; i < input.size(); ++i) {
        output[i] = output[i - 1] + alpha * (input[i] - output[i - 1]);
    }
    return output;
}

std::vector<double> notchBiquad(
    const std::vector<double>& input,
    double sampleRateHz,
    double notchHz,
    double q)
{
    if (input.empty() || notchHz <= 0.0 || notchHz >= sampleRateHz * 0.5) return input;

    const double w0 = 2.0 * Pi * notchHz / sampleRateHz;
    const double cosW0 = std::cos(w0);
    const double alpha = std::sin(w0) / (2.0 * q);

    const double b0 = 1.0;
    const double b1 = -2.0 * cosW0;
    const double b2 = 1.0;
    const double a0 = 1.0 + alpha;
    const double a1 = -2.0 * cosW0;
    const double a2 = 1.0 - alpha;

    std::vector<double> output(input.size(), 0.0);
    double x1 = 0.0;
    double x2 = 0.0;
    double y1 = 0.0;
    double y2 = 0.0;
    for (std::size_t i = 0; i < input.size(); ++i) {
        const double x0 = input[i];
        const double y0 = (b0 / a0) * x0 + (b1 / a0) * x1 + (b2 / a0) * x2
            - (a1 / a0) * y1 - (a2 / a0) * y2;
        output[i] = y0;
        x2 = x1;
        x1 = x0;
        y2 = y1;
        y1 = y0;
    }
    return output;
}

std::vector<double> applyPreprocessFilters(
    const std::vector<double>& input,
    const StreamProcessorConfig& config)
{
    auto filtered = highPassFirstOrder(input, config.targetSampleRateHz, config.highPassHz);
    filtered = lowPassFirstOrder(filtered, config.targetSampleRateHz, config.lowPassHz);
    for (double notchHz : config.notchHz) {
        filtered = notchBiquad(filtered, config.targetSampleRateHz, notchHz, config.notchQ);
    }
    return filtered;
}

std::size_t roundedSampleCount(double sampleRateHz, double seconds)
{
    return static_cast<std::size_t>(std::llround(sampleRateHz * seconds));
}

}  // namespace

RequirementV1StreamProcessor::RequirementV1StreamProcessor(
    ElectrodeGrid grid,
    StreamProcessorConfig config)
    : grid_(std::move(grid))
    , config_(std::move(config))
{
    validateConfig(config_);
}

std::vector<std::vector<double>> RequirementV1StreamProcessor::preprocess(
    const std::vector<std::vector<double>>& rawChannels) const
{
    validateRawChannels(rawChannels);

    const double rawFactor = config_.inputSampleRateHz / config_.targetSampleRateHz;
    const int factor = static_cast<int>(std::llround(rawFactor));
    if (factor <= 0 || std::abs(rawFactor - static_cast<double>(factor)) > 1e-6) {
        throw std::invalid_argument("input sample rate must be an integer multiple of target sample rate");
    }

    std::vector<std::vector<double>> processed;
    processed.reserve(rawChannels.size());
    for (const auto& channel : rawChannels) {
        processed.push_back(applyPreprocessFilters(downsampleByFactor(channel, factor), config_));
    }
    return processed;
}

std::vector<double> RequirementV1StreamProcessor::calibrateBaselines(
    const std::vector<std::vector<double>>& rawChannels) const
{
    const auto processed = preprocess(rawChannels);
    const auto windows = computeWindowsFromPreprocessed(processed, std::vector<double>(ElectrodeGrid::Count, 1.0));
    if (windows.empty()) {
        throw std::invalid_argument("not enough samples to calibrate baseline");
    }

    std::vector<double> baselines(ElectrodeGrid::Count, 0.0);
    for (const auto& window : windows) {
        for (std::size_t i = 0; i < window.samples.size(); ++i) {
            baselines[i] += window.samples[i].bandPower;
        }
    }
    for (double& value : baselines) {
        value /= static_cast<double>(windows.size());
        if (value <= 0.0) {
            value = 1e-12;
        }
    }
    return baselines;
}

std::vector<PsdWindow> RequirementV1StreamProcessor::computeWindows(
    const std::vector<std::vector<double>>& rawChannels,
    const std::vector<double>& baselineBandPowers) const
{
    return computeWindowsFromPreprocessed(preprocess(rawChannels), baselineBandPowers);
}

std::vector<PsdWindow> RequirementV1StreamProcessor::computeWindowsFromPreprocessed(
    const std::vector<std::vector<double>>& channels,
    const std::vector<double>& baselineBandPowers) const
{
    if (channels.size() != ElectrodeGrid::Count || baselineBandPowers.size() != ElectrodeGrid::Count) {
        throw std::invalid_argument("expected 32 processed channels and 32 baseline values");
    }
    if (channels.empty() || channels[0].empty()) {
        throw std::invalid_argument("processed channels must not be empty");
    }
    const auto sampleCount = channels[0].size();
    for (const auto& channel : channels) {
        if (channel.size() != sampleCount) {
            throw std::invalid_argument("all processed channels must have the same sample count");
        }
    }

    const auto windowSamples = roundedSampleCount(config_.targetSampleRateHz, config_.windowSeconds);
    const auto stepSamples = roundedSampleCount(config_.targetSampleRateHz, config_.stepSeconds);
    if (windowSamples == 0 || stepSamples == 0) {
        throw std::invalid_argument("window and step must contain at least one sample");
    }
    if (sampleCount < windowSamples) {
        return {};
    }

    BandPowerConfig bandConfig{config_.targetSampleRateHz, config_.psdLowHz, config_.psdHighHz};
    std::vector<PsdWindow> windows;
    for (std::size_t start = 0; start + windowSamples <= sampleCount; start += stepSamples) {
        PsdWindow window;
        window.startSeconds = static_cast<double>(start) / config_.targetSampleRateHz;
        window.endSeconds = static_cast<double>(start + windowSamples) / config_.targetSampleRateHz;
        window.samples.reserve(ElectrodeGrid::Count);

        for (int channelIndex = 0; channelIndex < ElectrodeGrid::Count; ++channelIndex) {
            std::vector<double> segment(
                channels[channelIndex].begin() + static_cast<std::ptrdiff_t>(start),
                channels[channelIndex].begin() + static_cast<std::ptrdiff_t>(start + windowSamples));
            window.samples.push_back(BandPowerSample{
                grid_.byIndex(channelIndex).id,
                bandPowerDft(segment, bandConfig),
                baselineBandPowers[channelIndex] <= 0.0 ? 1e-12 : baselineBandPowers[channelIndex],
            });
        }
        windows.push_back(std::move(window));
    }
    return windows;
}

}  // namespace brainstim
