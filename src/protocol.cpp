#include "brainstim/protocol.h"

namespace brainstim {

std::string toString(StimShape shape)
{
    switch (shape) {
    case StimShape::Biphasic:
        return "Biphasic";
    case StimShape::BiphasicWithInterphaseDelay:
        return "BiphasicWithInterphaseDelay";
    case StimShape::Triphasic:
        return "Triphasic";
    }
    return "Unknown";
}

std::string toString(StimPolarity polarity)
{
    switch (polarity) {
    case StimPolarity::NegativeFirst:
        return "NegativeFirst";
    case StimPolarity::PositiveFirst:
        return "PositiveFirst";
    }
    return "Unknown";
}

std::string toString(PulseMode mode)
{
    switch (mode) {
    case PulseMode::SinglePulse:
        return "SinglePulse";
    case PulseMode::PulseTrain:
        return "PulseTrain";
    }
    return "Unknown";
}

}  // namespace brainstim
