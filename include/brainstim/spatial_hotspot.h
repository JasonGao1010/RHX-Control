#pragma once

#include "brainstim/electrode_grid.h"

#include <map>
#include <string>
#include <vector>

namespace brainstim {

struct BandPowerSample {
    std::string electrodeId;
    double bandPower = 0.0;
    double baselineBandPower = 1.0;
};

struct SpatialHotspotConfig {
    double coreRatioThreshold = 3.0;
    double quietRatioThreshold = 2.0;
    int minHotCoreChannels = 3;
};

struct HotspotRegion {
    bool detected = false;
    int row = -1;
    int col = -1;
    std::vector<std::string> coreIds;
    std::vector<std::string> hotCoreIds;
    std::vector<std::string> subcoreIds;
    double score = 0.0;
};

class SpatialHotspotAnalyzer {
public:
    explicit SpatialHotspotAnalyzer(
        ElectrodeGrid grid,
        SpatialHotspotConfig config = SpatialHotspotConfig{});

    HotspotRegion analyze(const std::vector<BandPowerSample>& samples) const;
    bool quiet(const HotspotRegion& region, const std::vector<BandPowerSample>& samples) const;
    bool coreAboveStopThreshold(
        const HotspotRegion& region,
        const std::vector<BandPowerSample>& samples) const;
    double ratioFor(const std::string& electrodeId, const std::vector<BandPowerSample>& samples) const;

private:
    std::map<std::string, double> ratios(const std::vector<BandPowerSample>& samples) const;
    std::vector<std::string> coreIds(int row, int col) const;
    std::vector<std::string> subcoreIds(int row, int col) const;

    ElectrodeGrid grid_;
    SpatialHotspotConfig config_;
};

}  // namespace brainstim
