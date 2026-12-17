package io.ejemplo.redp;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PetriNetTest {
    @Test
    void fireMovesTokensAccordingToArcs() {
        PetriNet net = new PetriNet();
        net.addPlace("P0", 2);
        net.addPlace("P1", 0);
        net.addTransition("T0");
        net.connectInput("in1", "P0", "T0", 2);
        net.connectOutput("out1", "T0", "P1", 1);

        assertTrue(net.isEnabled("T0"));
        net.fire("T0");
        // P0 pierde 2, P1 gana 1
        // No tenemos getters públicos para tokens desde la red, validamos por segundo disparo
        assertFalse(net.isEnabled("T0"));
    }
}


