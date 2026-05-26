#pragma once

#include "brainstim/electrode_grid.h"
#include "brainstim/spatial_hotspot.h"

#include <vector>

namespace brainstim {

struct StreamProcessorConfig {
    double inputSampleRateHz = 30000.0;
    double targetSampleRateHz = 2000.0;
    double highPassHz = 0.1;
    double lowPassHz = 200.0;
    std::vector<double> notchHz = {50.0, 150.0, 200.0};
    double notchQ = 30.0;
    double psdLowHz = 20.0;
    double psdHighHz = 40.0;
    double windowSeconds = 1.0;
    double stepSeconds = 0.5;
};

struct PsdWindow {
    double startSeconds = 0.0;
    double endSeconds = 0.0;
    std::vector<BandPowerSample> samples;
};

class RequirementV1StreamProcessor {
public:
    explicit RequirementV1StreamProcessor(
        ElectrodeGrid grid,
        StreamProcessorConfig config = StreamProcessorConfig{});

    std::vector<std::vector<double>> preprocess(
        const std::vector<std::vector<double>>& rawChannels) const;

    std::vector<double> calibrateBaselines(
        const std::vector<std::vector<double>>& rawChannels) const;

    std::vector<PsdWindow> computeWindows(
        const std::vector<std::vector<double>>& rawChannels,
        const std::vector<double>& baselineBandPowers) const;

    const StreamProcessorConfig& config() const { return config_; }

private:
    std::vector<PsdWindow> computeWindowsFromPreprocessed(
        const std::vector<std::vector<double>>& channels,
        const std::vector<double>& baselineBandPowers) const;

    ElectrodeGrid grid_;
    StreamProcessorConfig config_;
};

}  // namespace brainstim
