#include "brainstim/electrode_grid.h"

#include <sstream>

namespace brainstim {

ElectrodeGrid ElectrodeGrid::defaultRhs32()
{
    ElectrodeGrid grid;
    for (int index = 0; index < Count; ++index) {
        const int row = index / Cols;
        const int col = index % Cols;
        const int stream = index / 16;
        const int channel = index % 16;

        std::ostringstream id;
        id << 'E';
        if (index < 10) id << '0';
        id << index;

        grid.electrodes_[index] = ElectrodeAddress{id.str(), row, col, stream, channel};
    }
    return grid;
}

const ElectrodeAddress& ElectrodeGrid::at(int row, int col) const
{
    if (row < 0 || row >= Rows || col < 0 || col >= Cols) {
        throw std::out_of_range("electrode row/col out of range");
    }
    return electrodes_[row * Cols + col];
}

const ElectrodeAddress& ElectrodeGrid::byIndex(int index) const
{
    if (index < 0 || index >= Count) {
        throw std::out_of_range("electrode index out of range");
    }
    return electrodes_[index];
}

const ElectrodeAddress& ElectrodeGrid::byId(const std::string& id) const
{
    for (const auto& electrode : electrodes_) {
        if (electrode.id == id) return electrode;
    }
    throw std::out_of_range("unknown electrode id: " + id);
}

}  // namespace brainstim
