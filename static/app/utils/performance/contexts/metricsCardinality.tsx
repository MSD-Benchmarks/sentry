import type {ReactNode} from 'react';
import {createContext, useContext, useEffect} from 'react';
import type {Location} from 'history';

import type {Organization} from 'sentry/types/organization';
import {trackAnalytics} from 'sentry/utils/analytics';
import {canUseMetricsData} from 'sentry/utils/performance/contexts/metricsEnhancedSetting';

export interface MetricDataSwitcherOutcome {
  forceTransactionsOnly: boolean;
  compatibleProjects?: number[];
  shouldNotifyUnnamedTransactions?: boolean;
  shouldWarnIncompatibleSDK?: boolean;
}
export interface MetricsCardinalityContext {
  isLoading: boolean;
  outcome?: MetricDataSwitcherOutcome;
}

const MetricsCardinalityCtx = createContext<MetricsCardinalityContext | undefined>(
  undefined
);

/**
 * This provider determines whether the metrics data is storing performance information correctly before we
 * make dozens of requests on pages such as performance landing and dashboards.
 */
export function MetricsCardinalityProvider(props: {
  children: ReactNode;
  location: Location;
  organization: Organization;
  sendOutcomeAnalytics?: boolean;
}) {
  const isUsingMetrics = canUseMetricsData(props.organization);

  if (!isUsingMetrics) {
    return (
      <MetricsCardinalityCtx
        value={{
          isLoading: false,
          outcome: {
            forceTransactionsOnly: true,
          },
        }}
      >
        {props.children}
      </MetricsCardinalityCtx>
    );
  }

  return (
    <Provider
      sendOutcomeAnalytics={props.sendOutcomeAnalytics}
      organization={props.organization}
      value={{
        isLoading: false,
        outcome: {
          forceTransactionsOnly: false,
        },
      }}
    >
      {props.children}
    </Provider>
  );
}

function Provider(props: {
  children: ReactNode;
  organization: Organization;
  value: MetricsCardinalityContext;
  sendOutcomeAnalytics?: boolean;
}) {
  const fallbackFromNull = props.value.outcome?.shouldWarnIncompatibleSDK ?? false;
  const fallbackFromUnparam =
    props.value.outcome?.shouldNotifyUnnamedTransactions ?? false;
  const isOnMetrics = !props.value.outcome?.forceTransactionsOnly;
  useEffect(() => {
    if (!props.value.isLoading && props.sendOutcomeAnalytics) {
      trackAnalytics('performance_views.mep.metrics_outcome', {
        organization: props.organization,
        is_on_metrics: isOnMetrics,
        fallback_from_null: fallbackFromNull,
        fallback_from_unparam: fallbackFromUnparam,
      });
    }
  }, [
    props.organization,
    props.value.isLoading,
    isOnMetrics,
    fallbackFromUnparam,
    fallbackFromNull,
    props.sendOutcomeAnalytics,
  ]);
  return <MetricsCardinalityCtx {...props}>{props.children}</MetricsCardinalityCtx>;
}

export function useMetricsCardinalityContext(): MetricsCardinalityContext | undefined {
  return useContext(MetricsCardinalityCtx);
}
