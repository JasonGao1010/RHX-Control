#include "brainstim/mock_backend.h"

namespace brainstim {

void MockBackend::upload(const std::vector<CompiledStimPlan>& plans)
{
    uploaded_.clear();
    stopped_ = false;
    for (const auto& plan : plans) {
        uploaded_.push_back(BackendCommand{plan.electrode.id, plan});
        events_.push_back("upload:" + plan.electrode.id);
    }
}

void MockBackend::triggerOn(const std::string& electrodeId)
{
    stopped_ = false;
    events_.push_back("trigger_on:" + electrodeId);
}

void MockBackend::triggerOff(const std::string& electrodeId)
{
    events_.push_back("trigger_off:" + electrodeId);
}

void MockBackend::stopAll()
{
    stopped_ = true;
    events_.push_back("stop_all");
}

}  // namespace brainstim
