package com.dominikcebula.spring.ai.agent;

import org.springframework.ai.ollama.api.ThinkOption;
import org.springframework.ai.model.ollama.autoconfigure.OllamaChatProperties;
import org.springframework.beans.factory.config.BeanPostProcessor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;

@Configuration(proxyBeanMethods = false)
@Profile("local-research")
public class LocalModelConfiguration {
    // Spring AI 1.1.4 exposes ThinkOption as an interface; YAML cannot instantiate it.
    @Bean
    static BeanPostProcessor localThinkingOption() {
        return new BeanPostProcessor() {
            @Override
            public Object postProcessBeforeInitialization(Object bean, String name) {
                if (bean instanceof OllamaChatProperties properties) {
                    properties.getOptions().setThinkOption(new ThinkOption.ThinkBoolean(false));
                }
                return bean;
            }
        };
    }
}
