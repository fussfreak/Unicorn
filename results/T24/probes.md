# T24 laptop probes (validation 5042-5046 only)

| Probe | flags | episodes | params (ctrl) | s/ep (ctrl) | best val (ctrl) | best ep (ctrl) | worst after ep 100 (ctrl) | within 5 % ep (ctrl) |
|---|---|---|---|---|---|---|---|---|
| t24p_graph_cologne_network_8_seed1 | mixer=graph | 500 (done) | 37,218 (75,138) | 6.8 (5.7) | **0.1988** (0.1982) | 499 (249) | 0.261 (0.24) | 299 (249) |
| t24p_graphln_grid_network_4_4_seed3 | mixer=graph norm=layer | 125 (capped) | 38,882 (214,914) | 52.2 (n/a) | **0.1400** (0.1468) | 99 (49) | None (None) | 99 (49) |
| t24p_graphmove_cologne_network_8_seed1 | mixer=graph phase_head=movement | 500 (done) | 38,402 (75,138) | 6.1 (5.7) | **0.1708** (0.1982) | 149 (249) | 0.2177 (0.24) | 149 (249) |
| t24p_graphlnmove_cologne_network_8_seed1 | mixer=graph norm=layer phase_head=movement | 500 (done) | 39,042 (75,138) | 7.3 (5.7) | **0.1815** (0.1982) | 349 (249) | 0.2077 (0.24) | 99 (249) |

Curves at the shared validation episodes (probe / control):

* t24p_graph_cologne_network_8_seed1: 49: 0.2731 / 0.356, 99: 0.2362 / 0.2928, 149: 0.2523 / 0.24, 199: 0.261 / 0.2082, 249: 0.2193 / 0.1982, 299: 0.2058 / 0.2071, 349: 0.2057 / 0.2244, 399: 0.2098 / 0.2058, 449: 0.2163 / 0.2053, 499: 0.1988 / 0.2267
* t24p_graphln_grid_network_4_4_seed3: 49: 0.1681 / 0.1468, 99: 0.14 / 2.2877
* t24p_graphmove_cologne_network_8_seed1: 49: 0.2063 / 0.356, 99: 0.1819 / 0.2928, 149: 0.1708 / 0.24, 199: 0.1937 / 0.2082, 249: 0.2005 / 0.1982, 299: 0.1844 / 0.2071, 349: 0.1727 / 0.2244, 399: 0.1904 / 0.2058, 449: 0.1826 / 0.2053, 499: 0.2177 / 0.2267
* t24p_graphlnmove_cologne_network_8_seed1: 49: 0.1949 / 0.356, 99: 0.1831 / 0.2928, 149: 0.1968 / 0.24, 199: 0.1859 / 0.2082, 249: 0.1905 / 0.1982, 299: 0.1905 / 0.2071, 349: 0.1815 / 0.2244, 399: 0.2077 / 0.2058, 449: 0.1919 / 0.2053, 499: 0.1834 / 0.2267
