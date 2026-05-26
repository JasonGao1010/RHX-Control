#include "brainstim/closed_loop_controller.h"
#include "brainstim/electrode_grid.h"
#include "brainstim/spatial_hotspot.h"

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

namespace py = pybind11;

namespace brainstim {
namespace {

std::vector<BandPowerSample> samplesFromPattern(const ElectrodeGrid& grid, const std::string& pattern)
{
    std::vector<BandPowerSample> samples;
    samples.reserve(ElectrodeGrid::Count);
    for (int index = 0; index < ElectrodeGrid::Count; ++index) {
        samples.push_back(BandPowerSample{grid.byIndex(index).id, 1.5, 1.0});
    }

    auto setRatio = [&](const std::string& electrodeId, double ratio) {
        for (auto& sample : samples) {
            if (sample.electrodeId == electrodeId) {
                sample.bandPower = ratio;
                return;
            }
        }
    };

    if (pattern == "hotspot") {
        setRatio("E10", 3.5);
        setRatio("E11", 3.4);
        setRatio("E18", 3.3);
    } else if (pattern == "baseline") {
        for (auto& sample : samples) sample.bandPower = 1.0;
    } else if (pattern != "quiet") {
        throw std::invalid_argument("unknown data pattern: " + pattern);
    }

    return samples;
}

class PyIntanController {
public:
    PyIntanController()
        : grid_(ElectrodeGrid::defaultRhs32())
        , analyzer_(grid_)
        , controller_(analyzer_)
    {}

    py::dict connect()
    {
        connected_ = true;
        events_.push_back("connect:simulation");
        py::dict status;
        status["connected"] = true;
        status["mode"] = "simulation";
        status["hardware_output"] = false;
        return status;
    }

    py::dict configureStim()
    {
        requireConnected();
        events_.push_back("configure_stim:dry_run");
        py::dict status;
        status["configured"] = true;
        status["hardware_output"] = false;
        return status;
    }

    py::dict start()
    {
        requireConnected();
        acquisitionStarted_ = true;
        events_.push_back("start:acquisition");
        py::dict status;
        status["started"] = true;
        status["mode"] = "simulation";
        status["channels"] = ElectrodeGrid::Count;
        status["input_sample_rate_hz"] = 30000.0;
        status["processed_sample_rate_hz"] = 2000.0;
        status["hardware_output"] = false;
        return status;
    }

    std::vector<BandPowerSample> readData(const std::string& pattern = "quiet")
    {
        requireConnected();
        ++readCount_;
        sampleCache_ = samplesFromPattern(grid_, pattern);
        return sampleCache_;
    }

    py::dict calculate(const std::vector<BandPowerSample>& samples)
    {
        if (samples.empty()) {
            throw std::invalid_argument("samples must not be empty");
        }

        const HotspotRegion region = analyzer_.analyze(samples);
        std::string maxRatioElectrode = samples.front().electrodeId;
        double maxRatio = ratioFor(samples.front());
        py::list hotIds;
        for (const auto& sample : samples) {
            const double ratio = ratioFor(sample);
            if (ratio > maxRatio) {
                maxRatio = ratio;
                maxRatioElectrode = sample.electrodeId;
            }
            if (ratio > 3.0) {
                hotIds.append(sample.electrodeId);
            }
        }

        py::dict feature;
        feature["channel_count"] = samples.size();
        feature["max_ratio_electrode"] = maxRatioElectrode;
        feature["max_ratio"] = maxRatio;
        feature["hot_ids"] = hotIds;
        feature["region"] = region;
        feature["triggered"] = region.detected;
        return feature;
    }

    HotspotRegion detectRegion(const std::vector<BandPowerSample>& samples) const
    {
        return analyzer_.analyze(samples);
    }

    ClosedLoopDecision update(
        double timeSeconds,
        const std::vector<BandPowerSample>& samples,
        const HotspotRegion& region)
    {
        requireConnected();
        return controller_.update(timeSeconds, region, samples);
    }

    void applyDecision(const ClosedLoopDecision& decision)
    {
        requireConnected();
        for (const auto& target : decision.startTargets) {
            startStim(target);
        }
        for (const auto& electrodeId : decision.stopTargets) {
            stopStim(electrodeId);
        }
        if (decision.safetyStop && decision.stopTargets.empty()) {
            events_.push_back("stop_all");
        }
    }

    void sendTrigger(const std::string& name = "F1")
    {
        requireConnected();
        events_.push_back("trigger:" + name);
    }

    void startStim(const StimTarget& target)
    {
        requireConnected();
        events_.push_back("start:" + target.electrodeId + ":" + target.protocolLabel);
    }

    void stopStim(const std::string& electrodeId)
    {
        requireConnected();
        events_.push_back("stop:" + electrodeId);
    }

    const std::vector<std::string>& events() const { return events_; }

    py::dict status() const
    {
        py::dict status;
        status["connected"] = connected_;
        status["acquisition_started"] = acquisitionStarted_;
        status["cached_sample_count"] = sampleCache_.size();
        status["read_count"] = readCount_;
        status["hardware_output"] = false;
        return status;
    }

private:
    double ratioFor(const BandPowerSample& sample) const
    {
        if (sample.baselineBandPower <= 0.0) {
            return sample.bandPower > 0.0 ? std::numeric_limits<double>::infinity() : 0.0;
        }
        return sample.bandPower / sample.baselineBandPower;
    }

    void requireConnected() const
    {
        if (!connected_) throw std::runtime_error("controller is not connected");
    }

    ElectrodeGrid grid_;
    SpatialHotspotAnalyzer analyzer_;
    ClosedLoopController controller_;
    bool connected_ = false;
    bool acquisitionStarted_ = false;
    std::vector<BandPowerSample> sampleCache_;
    int readCount_ = 0;
    std::vector<std::string> events_;
};

}  // namespace
}  // namespace brainstim

PYBIND11_MODULE(intan_api, m)
{
    m.doc() = "Software-only BrainStim pybind11 facade. No hardware output is enabled.";

    py::class_<brainstim::BandPowerSample>(m, "BandPowerSample")
        .def(py::init<>())
        .def_readwrite("electrode_id", &brainstim::BandPowerSample::electrodeId)
        .def_readwrite("band_power", &brainstim::BandPowerSample::bandPower)
        .def_readwrite("baseline_band_power", &brainstim::BandPowerSample::baselineBandPower);

    py::class_<brainstim::HotspotRegion>(m, "HotspotRegion")
        .def(py::init<>())
        .def_readwrite("detected", &brainstim::HotspotRegion::detected)
        .def_readwrite("row", &brainstim::HotspotRegion::row)
        .def_readwrite("col", &brainstim::HotspotRegion::col)
        .def_readwrite("core_ids", &brainstim::HotspotRegion::coreIds)
        .def_readwrite("hot_core_ids", &brainstim::HotspotRegion::hotCoreIds)
        .def_readwrite("subcore_ids", &brainstim::HotspotRegion::subcoreIds)
        .def_readwrite("score", &brainstim::HotspotRegion::score);

    py::class_<brainstim::StimTarget>(m, "StimTarget")
        .def(py::init<>())
        .def_readwrite("electrode_id", &brainstim::StimTarget::electrodeId)
        .def_readwrite("protocol_label", &brainstim::StimTarget::protocolLabel);

    py::enum_<brainstim::ClosedLoopState>(m, "ClosedLoopState")
        .value("Monitoring", brainstim::ClosedLoopState::Monitoring)
        .value("StimOn", brainstim::ClosedLoopState::StimOn)
        .value("StimOff", brainstim::ClosedLoopState::StimOff);

    py::class_<brainstim::ClosedLoopDecision>(m, "ClosedLoopDecision")
        .def(py::init<>())
        .def_readwrite("state", &brainstim::ClosedLoopDecision::state)
        .def_readwrite("region_changed", &brainstim::ClosedLoopDecision::regionChanged)
        .def_readwrite("quiet", &brainstim::ClosedLoopDecision::quiet)
        .def_readwrite("safety_stop", &brainstim::ClosedLoopDecision::safetyStop)
        .def_readwrite("start_targets", &brainstim::ClosedLoopDecision::startTargets)
        .def_readwrite("stop_targets", &brainstim::ClosedLoopDecision::stopTargets);

    py::class_<brainstim::PyIntanController>(m, "IntanController")
        .def(py::init<>())
        .def("connect", &brainstim::PyIntanController::connect)
        .def("configure_stim", &brainstim::PyIntanController::configureStim)
        .def("start", &brainstim::PyIntanController::start)
        .def("read_data", &brainstim::PyIntanController::readData, py::arg("pattern") = "quiet")
        .def("calculate", &brainstim::PyIntanController::calculate)
        .def("detect_region", &brainstim::PyIntanController::detectRegion)
        .def("update", &brainstim::PyIntanController::update)
        .def("apply_decision", &brainstim::PyIntanController::applyDecision)
        .def("send_trigger", &brainstim::PyIntanController::sendTrigger, py::arg("name") = "F1")
        .def("start_stim", &brainstim::PyIntanController::startStim)
        .def("stop_stim", &brainstim::PyIntanController::stopStim)
        .def("status", &brainstim::PyIntanController::status)
        .def_property_readonly("events", &brainstim::PyIntanController::events);
}
