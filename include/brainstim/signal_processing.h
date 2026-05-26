#pragma once

#include <vector>

namespace brainstim {

struct BandPowerConfig {
    double sampleRateHz = 2000.0;
    double lowHz = 20.0;
    double highHz = 40.0;
};

double bandPowerDft(const std::vector<double>& samples, const BandPowerConfig& config);

}  // namespace brainstim
