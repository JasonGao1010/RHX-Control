#include "brainstim/spatial_hotspot.h"

#include <algorithm>
#include <limits>
#include <stdexcept>
#include <utility>

namespace brainstim {

SpatialHotspotAnalyzer::SpatialHotspotAnalyzer(ElectrodeGrid grid, SpatialHotspotConfig config)
    : grid_(std::move(grid)), config_(config)
{
    if (config_.coreRatioThreshold <= 0.0 || config_.quietRatioThreshold <= 0.0) {
        throw std::invalid_argument("hotspot thresholds must be positive");
    }
    if (config_.minHotCoreChannels < 1 || config_.minHotCoreChannels > 4) {
        throw std::invalid_argument("min hot core channels must be in 1..4");
    }
}

HotspotRegion SpatialHotspotAnalyzer::analyze(const std::vector<BandPowerSample>& samples) const
{
    const auto ratioById = ratios(samples);
    HotspotRegion best;

    for (int row = 0; row < ElectrodeGrid::Rows - 1; ++row) {
        for (int col = 0; col < ElectrodeGrid::Cols - 1; ++col) {
            const auto candidateCoreIds = coreIds(row, col);
            std::vector<std::string> hotIds;
            double score = 0.0;

            for (const auto& electrodeId : candidateCoreIds) {
                const auto it = ratioById.find(electrodeId);
                const double ratio = it == ratioById.end() ? 0.0 : it->second;
                score += ratio;
                if (ratio > config_.coreRatioThreshold) {
                    hotIds.push_back(electrodeId);
                }
            }

            if (static_cast<int>(hotIds.size()) < config_.minHotCoreChannels) continue;
            if (best.detected && score <= best.score) continue;

            best.detected = true;
            best.row = row;
            best.col = col;
            best.coreIds = candidateCoreIds;
            best.hotCoreIds = hotIds;
            best.subcoreIds = subcoreIds(row, col);
            best.score = score;
        }
    }

    return best;
}

bool SpatialHotspotAnalyzer::quiet(
    const HotspotRegion& region,
    const std::vector<BandPowerSample>& samples) const
{
    if (!region.detected) return false;

    const auto ratioById = ratios(samples);
    auto belowQuiet = [&](const std::string& electrodeId) {
        const auto it = ratioById.find(electrodeId);
        return it != ratioById.end() && it->second < config_.quietRatioThreshold;
    };

    return std::all_of(region.coreIds.begin(), region.coreIds.end(), belowQuiet) &&
        std::all_of(region.subcoreIds.begin(), region.subcoreIds.end(), belowQuiet);
}

bool SpatialHotspotAnalyzer::coreAboveStopThreshold(
    const HotspotRegion& region,
    const std::vector<BandPowerSample>& samples) const
{
    if (!region.detected) return false;

    const auto ratioById = ratios(samples);
    return std::any_of(region.coreIds.begin(), region.coreIds.end(), [&](const std::string& electrodeId) {
        const auto it = ratioById.find(electrodeId);
        const double ratio = it == ratioById.end() ? 0.0 : it->second;
        return ratio > config_.coreRatioThreshold;
    });
}

double SpatialHotspotAnalyzer::ratioFor(
    const std::string& electrodeId,
    const std::vector<BandPowerSample>& samples) const
{
    const auto ratioById = ratios(samples);
    const auto it = ratioById.find(electrodeId);
    if (it == ratioById.end()) return 0.0;
    return it->second;
}

std::map<std::string, double> SpatialHotspotAnalyzer::ratios(
    const std::vector<BandPowerSample>& samples) const
{
    std::map<std::string, double> ratioById;
    for (const auto& sample : samples) {
        if (sample.baselineBandPower <= 0.0) {
            ratioById[sample.electrodeId] = sample.bandPower > 0.0
                ? std::numeric_limits<double>::infinity()
                : 0.0;
        } else {
            ratioById[sample.electrodeId] = sample.bandPower / sample.baselineBandPower;
        }
    }
    return ratioById;
}

std::vector<std::string> SpatialHotspotAnalyzer::coreIds(int row, int col) const
{
    return {
        grid_.at(row, col).id,
        grid_.at(row, col + 1).id,
        grid_.at(row + 1, col).id,
        grid_.at(row + 1, col + 1).id,
    };
}

std::vector<std::string> SpatialHotspotAnalyzer::subcoreIds(int row, int col) const
{
    std::vector<std::string> ids;

    if (row - 1 >= 0) {
        ids.push_back(grid_.at(row - 1, col).id);
        ids.push_back(grid_.at(row - 1, col + 1).id);
    }
    if (row + 2 < ElectrodeGrid::Rows) {
        ids.push_back(grid_.at(row + 2, col).id);
        ids.push_back(grid_.at(row + 2, col + 1).id);
    }
    if (col - 1 >= 0) {
        ids.push_back(grid_.at(row, col - 1).id);
        ids.push_back(grid_.at(row + 1, col - 1).id);
    }
    if (col + 2 < ElectrodeGrid::Cols) {
        ids.push_back(grid_.at(row, col + 2).id);
        ids.push_back(grid_.at(row + 1, col + 2).id);
    }

    return ids;
}

}  // namespace brainstim
