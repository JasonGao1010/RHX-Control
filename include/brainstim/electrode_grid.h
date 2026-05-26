#pragma once

#include <array>
#include <stdexcept>
#include <string>

namespace brainstim {

struct ElectrodeAddress {
    std::string id;
    int row = 0;
    int col = 0;
    int stream = 0;
    int channel = 0;
};

class ElectrodeGrid {
public:
    static constexpr int Rows = 4;
    static constexpr int Cols = 8;
    static constexpr int Count = Rows * Cols;

    static ElectrodeGrid defaultRhs32();

    const ElectrodeAddress& at(int row, int col) const;
    const ElectrodeAddress& byIndex(int index) const;
    const ElectrodeAddress& byId(const std::string& id) const;

private:
    std::array<ElectrodeAddress, Count> electrodes_{};
};

}  // namespace brainstim
